import requests
import time
import json
from playwright.sync_api import sync_playwright # 引入浏览器自动化库

INITIAL_LAYOUT = {
    # 容器本身 (通常不动)
    "hud_wrapper":     {"visible": True, "scale": 1.0, "x": 10, "y": 0, "text": ""},
    
    # --- 左上组件 (导航) ---
    # 画布宽1000，左边留50px边距
    # 位于分割线(y=180)之上
    "left_panel_top":  {"visible": True, "scale": 1.0, "x": 300,  "y": 100, "text": ""},
    "val_dist_next":   {"visible": True, "scale": 1.0, "x": 0,   "y": 50,  "text": "3km"},
    
    # --- 左下组件 (路名) ---
    # 位于分割线(y=180)之下，稍微留点空隙 -> y=250
    "left_panel_bottom":  {"visible": True, "scale": 1.0, "x": 300, "y": 210, "text": ""},
    "val_road_name":      {"visible": True, "scale": 1.0, "x": 30,  "y": -10,   "text": "主干道"}, 
    
    # --- 右上组件 (限速/档位) ---
    # 画布宽1000，组件宽约300 -> x = 1000 - 300 - 50 = 650
    "right_panel_top": {"visible": True, "scale": 1.0, "x": 620, "y": 115, "text": ""},
    "val_speed_limit": {"visible": True, "scale": 1.0, "x": 0,   "y": 0,  "text": "60"},
    "val_gear":        {"visible": True, "scale": 1.0, "x": 80,   "y": 15,  "text": "D"},
    "val_trip":        {"visible": True, "scale": 1.0, "x": 130,   "y": 25,  "text": "5.2km"},
    
    # --- 右下组件 (车距) ---
    # x 与右上角对齐 -> x=650
    "right_panel_bottom": {"visible": True, "scale": 1.0, "x": 630,"y": 200, "text": ""},
    "val_car_dist_label": {"visible": True, "scale": 1.0, "x": 0,  "y": 0,   "text": "车距:"},
    "val_car_dist":       {"visible": True, "scale": 1.0, "x": 55,  "y": 5,   "text": "17.4m"},

    # --- 中间速度表 ---
    # 容器宽1000，组件宽180。居中 x = (1000 - 180) / 2 = 410
    # y=50 稍微上移，让它看起来嵌入在白线的凹槽里
    "speedometer":     {"visible": True, "scale": 1.0, "x": 410, "y": 40, "text": ""},
    "val_speed":       {"visible": True, "scale": 1.0, "x": 45,   "y": 50,  "text": "56"},
    "val_speed_unit":  {"visible": True, "scale": 1.0, "x": 70,  "y": 120,  "text": "km/h"},

    # --- 分割线 (SVG) ---
    # 这条线贯穿左右，位于中间偏下的位置
    "separator_layer": {"visible": True, "scale": 1.0, "x": 0,   "y": 180,"text": ""},
}

class HUDClient:
    def __init__(self, host="http://127.0.0.1:5000"):
        self.base_url = host # 保存基础 URL 用于浏览器访问
        self.api_url = f"{host}/api/admin"

    def get_layout(self):
        """
        获取当前所有组件的布局和信息。
        返回格式: {'val_speed': {'x': 400, 'y': 100, 'text': '60', ...}, ...}
        """
        try:
            resp = requests.get(self.api_url)
            return resp.json()
        except Exception as e:
            print(f"[Error] Get layout failed: {e}")
            return {}

    def set_component(self, element_id, x=None, y=None, scale=None, visible=None, text=None):
        """
        配置单个组件。
        :param element_id: 组件的 data-id (如 'val_speed', 'speedometer')
        :param x: 左边距 (px)
        :param y: 上边距 (px)
        :param scale: 缩放倍数 (1.0 为原始大小)
        :param visible: 是否显示 (True/False)
        :param text: 文本内容
        """
        payload = {}
        # 只有当参数不为 None 时才加入 payload，避免覆盖原有值
        if x is not None: payload['x'] = x
        if y is not None: payload['y'] = y
        if scale is not None: payload['scale'] = scale
        if visible is not None: payload['visible'] = visible
        if text is not None: payload['text'] = str(text)

        if not payload:
            return

        self._send_update({element_id: payload})

    def set_batch(self, config_dict):
        """
        批量配置多个组件。
        :param config_dict: { 'val_speed': {'text': '100', 'scale': 1.2}, ... }
        """
        self._send_update(config_dict)

    def reset_to_defaults(self):
        """
        恢复初始设置
        将所有组件的位置、大小、可见性重置为 INITIAL_LAYOUT 定义的状态
        """
        print("正在恢复初始设置...")
        self.set_batch(INITIAL_LAYOUT)
        print("恢复完成。")

    def _send_update(self, data):
        try:
            requests.post(self.api_url, json=data)
        except Exception as e:
            print(f"[Error] Update failed: {e}")

    def save_screenshot(self, filename="hud_capture.png"):
        """
        使用 Playwright 打开当前页面并截图
        """
        print(f">>> 正在截取当前界面，保存为: {filename} ...")
        
        with sync_playwright() as p:
            # 1. 启动无头浏览器
            browser = p.chromium.launch(headless=True)
            # 2. 设置视口大小 (根据 CSS 中的 1000x350，我们稍微大一点以免出现滚动条)
            page = browser.new_page(viewport={'width': 1000, 'height': 350})
            
            # 3. 访问页面
            page.goto(self.base_url)
            
            # 4. 关键等待：等待前端 JS 轮询 API 并渲染完成
            # 因为 index.html 每 200ms 轮询一次，我们等待 500ms 确保样式已同步
            page.wait_for_timeout(500) 
            
            # 5. 截图 (只截取 .hud-wrapper 元素，保证图片干净，没有白边)
            # 如果想截全屏，可以使用 page.screenshot(path=filename)
            try:
                locator = page.locator(".hud-wrapper")
                locator.screenshot(path=filename)
                print(">>> 截图成功！")
            except Exception as e:
                print(f"[Error] Screenshot failed: {e}")
            
            browser.close()

# --- 使用演示 ---

if __name__ == "__main__":
    hud = HUDClient()
    
    hud.save_screenshot("hud_default.png")

    print("1. 获取当前布局信息...")
    layout = hud.get_layout()
    print(json.dumps(layout, indent=2, ensure_ascii=False))
    
    time.sleep(1)

    print("2. 简单修改：更新速度和文字...")
    hud.set_component("val_speed", text="88")
    hud.set_component("val_road_name", text="进入高速")
    time.sleep(1)

    print("3. 位置调整：将速度表移到左边，并缩小...")
    # 原来大概在 x=410, y=60
    hud.set_component("speedometer", x=100, y=50, scale=0.8)
    # 同时把原来的左侧面板隐藏，防止重叠
    # hud.set_component("left_panel_top", visible=False)
    time.sleep(1.5)

    print("4. 动态效果：速度表变大并居中...")
    hud.set_component("speedometer", x=410, y=60, scale=1.5) # 1.5倍大
    hud.set_component("val_speed", text="120") # 速度飙升
    time.sleep(1.5)
    hud.save_screenshot("hud_warning.png")

    print("5. 批量操作：进入警告模式...")
    # 一次性发送多个指令
    hud.set_batch({
        "speedometer": {"scale": 1.0, "x": 410, "y": 60}, # 恢复位置
        "val_speed": {"text": "0"},
        "val_road_name": {"text": "停车检查"},
        "left_panel_top": {"visible": True}, # 恢复左侧
        "right_panel_top": {"visible": False}, # 隐藏右侧
        "separator_layer": {"y": 300} # 把分割线下移
    })
    time.sleep(1.5)
    
    
    print("2. 执行恢复...")
    hud.reset_to_defaults()
    
    print("演示结束。")