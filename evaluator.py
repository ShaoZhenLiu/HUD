import os
import base64
import json
from openai import OpenAI
from zai import ZhipuAiClient

# 默认权重配置 (可根据需求调整)
# 比如 HUD 设计可能更看重“整洁度”和“次序度”（信息读取效率）
DEFAULT_WEIGHTS = {
    "balance": 0.15,      # 平衡度
    "wholeness": 0.15,    # 整体度
    "unity": 0.20,        # 统一度
    "sequence": 0.30,     # 次序度 (对于HUD至关重要，决定视线流)
    "neatness": 0.20      # 整洁度
}

class HUDEvaluator:
    def __init__(self, api_key=None, model="gpt-4o"):
        # 如果未提供 key，尝试从环境变量获取
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("需要提供 OpenAI API Key")
        
        if "glm" in model:
            self.client = ZhipuAiClient(api_key=self.api_key)
        else:
            self.client = OpenAI(api_key=self.api_key)
        self.model = model

    def _encode_image(self, image_path):
        """将图片转换为 Base64 编码"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def _get_evaluation_prompt(self):
        """
        定义评估指标的 Prompt。
        让 AI 输出 JSON 格式，方便程序解析。
        """
        return """
你是一位资深的 UI/UX 设计专家，专注于车载 HUD (平视显示器) 的界面设计评估。
请根据以下 5 个美学与可用性维度，对上传的 HUD 界面截图进行评分（1-10分，10分为满分）。

评估维度定义：
1. **平衡度 (Balance)**: 界面左右、上下的视觉重量是否分布均匀？是否存在某一侧过于拥挤或空旷？
2. **整体度 (Wholeness)**: 界面元素是否形成一个有机的整体，而不是零散的部件拼凑？背景与前景是否协调？
3. **统一度 (Unity)**: 字体、颜色、图标风格、线条粗细是否保持一致？是否存在突兀的、风格不符的元素？
4. **次序度 (Sequence)**: 信息层级是否清晰？驾驶员能否第一时间看到最重要的数据（如速度）？视线流动是否顺畅？
5. **整洁度 (Neatness)**: 布局是否干净利落？**是否存在对象的重叠**？是否存在不必要的杂乱像素或令人困惑的对齐问题？

请严格输出为以下 JSON 格式，不要包含 Markdown 格式标记（如 ```json）：
{
    "reasoning": "简短的评价理由，指出做得好的地方和需要改进的地方（100字以内）",
    "scores": {
        "balance": <1-10>,
        "wholeness": <1-10>,
        "unity": <1-10>,
        "sequence": <1-10>,
        "neatness": <1-10>
    }
}
""".strip()

    def evaluate_image(self, image_path, weights=DEFAULT_WEIGHTS):
        """
        调用 VLM API 评价单张图片
        """
        if not os.path.exists(image_path):
            print(f"[Error] 图片不存在: {image_path}")
            return None

        base64_image = self._encode_image(image_path)
        prompt = self._get_evaluation_prompt()

        try:
            print(f">>> 正在请求 AI 评估图片: {image_path} ...")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}" if "glm" not in self.model else f"{base64_image}",
                                    # "detail": "high" # 使用高清模式以看清文字细节
                                },
                            },
                            {"type": "text", "text": "请评估这张 HUD 界面的设计质量。"},
                        ],
                    },
                ],
                # response_format={"type": "json_object"}, # 强制输出 JSON
                temperature=0.3 # 降低随机性，使评分更客观
            )

            # 解析结果
            result_text = response.choices[0].message.content.replace("```json", "").replace("```", "").replace("<|begin_of_box|>", "").replace("<|end_of_box|>", "").strip()
            print(f">>> 原始 API 响应: {result_text}")
            result_json = json.loads(result_text)
            
            # 计算加权总分
            scores = result_json.get("scores", {})
            weighted_score = 0.0
            total_weight = sum(weights.values())

            for key, weight in weights.items():
                score = scores.get(key, 0)
                weighted_score += score * weight
            
            # 归一化总分 (防止权重之和不为1)
            final_score = round(weighted_score / total_weight, 2)
            
            result_json["final_weighted_score"] = final_score
            return result_json

        except Exception as e:
            print(f"[Error] API 调用失败: {e}")
            return None

# --- 简单测试代码 ---
if __name__ == "__main__":
    # TODO 这个代码勉强可以用了，但是目前发现对于仅仅是布局不同的图片，评价结果差异较小，需要考虑别的方法（比如图像两两对比，比的角度还是这些指标，能够胜到最后的就是最好的布局）
    
    # 假设你已经有了这张图（如果没有，请先运行 controller.py 生成）
    test_image = "hud_default.png" 
    
    # 请填入你的 Key，或者确保环境变量 OPENAI_API_KEY 已设置
    api_key = "Your API Key Here"
    
    try:
        evaluator = HUDEvaluator(api_key=api_key, model="glm-4.5v") # 如果已有环境变量
        # evaluator = HUDEvaluator(api_key="your-key-here") # 如果直接传参
        
        result = evaluator.evaluate_image(test_image)
        
        if result:
            print("\n" + "="*40)
            print(f"图片: {test_image} 评估结果")
            print("="*40)
            print(f"总体加权得分: {result['final_weighted_score']} / 10")
            print("-" * 20)
            print("分项得分:")
            for k, v in result['scores'].items():
                print(f"  - {k.ljust(10)}: {v}")
            print("-" * 20)
            print(f"AI 评价:\n{result['reasoning']}")
            print("="*40)
            
    except ValueError as e:
        print(e)