import time
from controller import HUDClient
from evaluator import HUDEvaluator

def run_evaluation_pipeline():
    # 1. 初始化控制器和评估器
    hud = HUDClient() # 确保 app.py 已经在后台运行
    try:
        evaluator = HUDEvaluator() # 确保设置了 OPENAI_API_KEY
    except ValueError as e:
        print(f"初始化失败: {e}")
        return

    # 定义我们要测试的几种布局场景
    scenarios = [
        {
            "name": "Standard_Layout",
            "setup_func": hud.reset_to_defaults,
            "filename": "eval_standard.png"
        },
        {
            "name": "Crowded_Layout", # 模拟一个拥挤且不平衡的布局
            "setup_func": lambda: hud.set_batch({
                "speedometer": {"scale": 1.5, "x": 300, "y": 20},
                "val_speed": {"text": "120", "style": {"color": "red"}},
                "left_panel_top": {"x": 320, "y": 80}, # 挤在一起
                "right_panel_top": {"x": 350, "y": 150}, # 挤在一起
            }),
            "filename": "eval_crowded.png"
        },
        {
             "name": "Minimalist_Layout", # 极简布局
             "setup_func": lambda: hud.set_batch({
                 "left_panel_top": {"visible": False},
                 "right_panel_top": {"visible": False},
                 "left_panel_bottom": {"visible": False},
                 "right_panel_bottom": {"visible": False},
                 "speedometer": {"x": 410, "y": 60, "scale": 1.2},
                 "separator_layer": {"visible": False}
             }),
             "filename": "eval_minimal.png"
        }
    ]

    results_summary = []

    print(">>> 开始自动化布局评估流程...\n")

    for scenario in scenarios:
        print(f"--- 处理场景: {scenario['name']} ---")
        
        # 1. 设置布局
        print("1. 应用布局设置...")
        # 先重置，保证干净的起点
        if scenario['name'] != "Standard_Layout":
            hud.reset_to_defaults()
            time.sleep(0.5)
        
        # 执行场景特定的设置函数
        scenario['setup_func']()
        time.sleep(1) # 等待渲染稳定

        # 2. 截图
        print(f"2. 截图保存为 {scenario['filename']}...")
        hud.save_screenshot(scenario['filename'])

        # 3. AI 评分
        print("3. 调用 AI 进行美学评估...")
        evaluation = evaluator.evaluate_image(scenario['filename'])

        if evaluation:
            print(f"   -> 得分: {evaluation['final_weighted_score']}")
            results_summary.append({
                "scenario": scenario['name'],
                "score": evaluation['final_weighted_score'],
                "details": evaluation['scores'],
                "reasoning": evaluation['reasoning']
            })
        else:
            print("   -> 评估失败")
        
        print("\n")

    # 4. 输出最终报告
    print("="*60)
    print("最终评估报告总结")
    print("="*60)
    # 按分数从高到低排序
    results_summary.sort(key=lambda x: x['score'], reverse=True)

    for item in results_summary:
        print(f"场景: {item['scenario']}")
        print(f"总分: {item['score']}")
        print(f"分项: {item['details']}")
        print(f"评价: {item['reasoning']}")
        print("-" * 40)

if __name__ == "__main__":
    run_evaluation_pipeline()