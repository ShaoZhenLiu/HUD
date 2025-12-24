from flask import Flask, render_template, jsonify, request
import copy

app = Flask(__name__)

# --- 1. 定义初始的高层状态 (High-Level State) ---
# 这是给 Python 脚本看和改的，直观的坐标和属性
# 坐标原点 (0,0) 为 HUD 容器的左上角
DEFAULT_STATE = {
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

# 内存中的当前状态
current_state = copy.deepcopy(DEFAULT_STATE)

@app.route('/')
def index():
    return render_template('index_v2.html')

# --- 2. 面向 Python Controller 的接口 (API/Admin) ---
@app.route('/api/admin', methods=['GET', 'POST'])
def admin_api():
    """
    Python 脚本通过这个接口读取和修改布局。
    数据格式是扁平的：{ id: { x: 100, visible: false, text: "abc" } }
    """
    global current_state
    
    if request.method == 'GET':
        return jsonify(current_state)
    
    if request.method == 'POST':
        updates = request.json
        if not updates:
            return jsonify({"error": "No data"}), 400
        
        # 更新状态
        for element_id, props in updates.items():
            if element_id in current_state:
                current_state[element_id].update(props)
            else:
                # 允许新增 ID 控制（如果前端有对应 data-id）
                current_state[element_id] = props
                
        return jsonify({"status": "success", "state": current_state})

# --- 3. 面向 HTML 前端的接口 (API/View) ---
@app.route('/api/view', methods=['GET'])
def view_api():
    """
    前端轮询这个接口。
    服务器在这里负责将 x, y, scale 翻译成 CSS 样式。
    """
    rendered_view = {}
    
    for element_id, props in current_state.items():
        # 提取高层属性
        x = props.get('x', 0)
        y = props.get('y', 0)
        scale = props.get('scale', 1.0)
        visible = props.get('visible', True)
        text = props.get('text', None)
        
        # 转换为 CSS
        style = {
            "left": f"{x}px",
            "top": f"{y}px",
            "transform": f"scale({scale})",
            # 使用 transform-origin 保证缩放中心在左上角或中心，视 CSS 而定，这里配合 absolute 使用
            "opacity": "1" if visible else "0",
            # 如果 scale 为 0 也隐藏
            "display": "none" if scale == 0 else "" 
        }
        
        # 移除空值以保持 JSON 干净
        clean_style = {k: v for k, v in style.items() if v}

        rendered_view[element_id] = {
            "style": clean_style
        }
        
        if text is not None:
            rendered_view[element_id]["text"] = text

    return jsonify(rendered_view)

if __name__ == '__main__':
    app.run(debug=True, port=5000)