# HUD 界面设计优化系统

## 项目概述

这是一个车载 HUD (平视显示器) 界面设计与优化系统，通过结合前端可视化、API 控制和 AI 评估，实现 HUD 界面的动态调整和自动化优化。

## 功能特性

- **实时 HUD 界面渲染**：基于 Flask 的前端服务，支持动态更新界面元素
- **灵活的布局控制**：通过 API 接口实现对 HUD 组件的位置、大小、可见性和文本内容的精确控制
- **自动化评估系统**：使用 AI 模型 (支持 OpenAI GPT-4o 和智谱 GLM-4.5v) 对 HUD 设计进行美学和可用性评估
- **遗传算法优化**：通过遗传算法自动生成和优化 HUD 布局设计，寻找最优方案
- **多场景测试**：支持定义和测试不同的 HUD 布局场景

## 项目结构

```
HUD/
├── app.py                  # Flask 主应用，提供前端渲染和 API 服务
├── controller.py           # HUD 控制器，封装 API 调用逻辑
├── evaluator.py            # AI 评估器，用于对 HUD 设计进行评分
├── genetic_optimizer.py    # 遗传算法优化器，自动生成最优布局
├── main_pipeline.py        # 主流程，演示自动化评估流程
├── templates/
│   ├── index.html          # 旧版前端模板
│   └── index_v2.html       # 当前使用的前端模板
├── best_hud_layout.json    # 优化后的最佳布局参数
├── *.png                   # (自动生成) 截图文件图
└── README.md               # 项目说明文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install flask requests playwright openai
# 安装 Playwright 浏览器驱动
playwright install chromium
```

### 2. 启动前端服务

```bash
python app.py
```

服务将在 `http://127.0.0.1:5000` 启动，可以通过浏览器访问查看 HUD 界面。

### 3. 运行示例代码

#### 3.1 基础控制示例

```bash
python controller.py
```

此示例演示了 HUD 界面的基本控制功能，包括：
- 获取当前布局信息
- 更新速度和道路名称
- 调整速度表位置和大小
- 进入警告模式
- 截图保存

#### 3.2 自动化评估流程

```bash
python main_pipeline.py
```

此示例演示了自动化的 HUD 布局评估流程，包括：
- 测试标准布局、拥挤布局和极简布局
- 对每种布局进行截图
- 使用 AI 进行美学评估
- 生成评估报告

#### 3.3 遗传算法优化

```bash
python genetic_optimizer.py
```

此示例使用遗传算法自动优化 HUD 布局，包括：
- 随机生成初始布局种群
- 对每个布局进行 AI 评估
- 通过交叉和变异生成下一代
- 迭代优化，寻找最优布局
- 保存最佳布局参数和截图

## 配置说明

### 1. HUD 组件配置

在 `controller.py` 和 `app.py` 中定义了 HUD 组件的初始状态：

```python
DEFAULT_STATE = {
    "hud_wrapper":     {"visible": True, "scale": 1.0, "x": 10, "y": 0, "text": ""},
    "left_panel_top":  {"visible": True, "scale": 1.0, "x": 300,  "y": 100, "text": ""},
    "val_dist_next":   {"visible": True, "scale": 1.0, "x": 0,   "y": 50,  "text": "3km"},
    "left_panel_bottom":  {"visible": True, "scale": 1.0, "x": 300, "y": 210, "text": ""},
    "val_road_name":      {"visible": True, "scale": 1.0, "x": 30,  "y": -10,   "text": "主干道"},
    "right_panel_top": {"visible": True, "scale": 1.0, "x": 620, "y": 115, "text": ""},
    "val_speed_limit": {"visible": True, "scale": 1.0, "x": 0,   "y": 0,  "text": "60"},
    "val_gear":        {"visible": True, "scale": 1.0, "x": 80,   "y": 15,  "text": "D"},
    "val_trip":        {"visible": True, "scale": 1.0, "x": 130,   "y": 25,  "text": "5.2km"},
    "right_panel_bottom": {"visible": True, "scale": 1.0, "x": 630, "y": 200, "text": ""},
    "val_car_dist_label": {"visible": True, "scale": 1.0, "x": 0,  "y": 0,   "text": "车距:"},
    "val_car_dist":       {"visible": True, "scale": 1.0, "x": 55,  "y": 5,   "text": "17.4m"},
    "speedometer":     {"visible": True, "scale": 1.0, "x": 410, "y": 40, "text": ""},
    "val_speed":       {"visible": True, "scale": 1.0, "x": 45,   "y": 50,  "text": "56"},
    "val_speed_unit":  {"visible": True, "scale": 1.0, "x": 70,  "y": 120,  "text": "km/h"},
    "separator_layer": {"visible": True, "scale": 1.0, "x": 0,   "y": 180, "text": ""},
}
```

### 2. 遗传算法配置

在 `genetic_optimizer.py` 中定义了遗传算法的参数：

```python
POPULATION_SIZE = 4      # 种群大小
GENERATIONS = 3          # 迭代代数
MUTATION_RATE = 0.3      # 变异概率
ELITISM_COUNT = 1        # 精英策略保留数量
```

以及组件参数的约束范围：

```python
GENE_CONSTRAINTS = {
    "speedometer":        {"x": (300, 600), "y": (20, 150),  "scale": (0.8, 1.5)},
    "left_panel_top":     {"x": (10, 300),  "y": (20, 150),  "scale": (0.8, 1.2)},
    "right_panel_top":    {"x": (600, 900), "y": (20, 150),  "scale": (0.8, 1.2)},
    "left_panel_bottom":  {"x": (10, 300),  "y": (200, 300), "scale": (0.8, 1.2)},
    "right_panel_bottom": {"x": (600, 900), "y": (200, 300), "scale": (0.8, 1.2)},
    "separator_layer":    {"x": (0, 0),     "y": (150, 250), "scale": (1.0, 1.0)}
}
```

### 3. AI 评估配置

在 `evaluator.py` 中定义了评估指标和权重：

```python
DEFAULT_WEIGHTS = {
    "balance": 0.15,      # 平衡度
    "wholeness": 0.15,    # 整体度
    "unity": 0.20,        # 统一度
    "sequence": 0.30,     # 次序度
    "neatness": 0.20      # 整洁度
}
```

## 核心模块说明

### 1. app.py (Flask 应用)

提供两个主要 API 接口：
- `/api/admin`：用于读取和修改 HUD 布局配置
- `/api/view`：用于前端轮询获取渲染样式

### 2. controller.py (HUD 控制器)

封装了对 HUD API 的调用，提供：
- `set_component()`：设置单个组件属性
- `set_batch()`：批量设置多个组件属性
- `reset_to_defaults()`：恢复默认布局
- `save_screenshot()`：保存当前 HUD 界面截图

### 3. evaluator.py (AI 评估器)

实现对 HUD 设计的自动化评估：
- 支持多种 AI 模型
- 从 5 个维度进行评估：平衡度、整体度、统一度、次序度、整洁度
- 计算加权总分

### 4. genetic_optimizer.py (遗传算法优化器)

通过遗传算法自动优化 HUD 布局：
- 随机生成初始种群
- 使用 AI 评估器对每个个体进行评分
- 通过交叉和变异生成下一代
- 迭代优化，寻找最优布局

## 执行示例

### 1. 基础控制示例

```python
from controller import HUDClient
import time

# 初始化 HUD 客户端
hud = HUDClient()

# 获取当前布局
layout = hud.get_layout()
print(layout)

# 更新速度显示
hud.set_component("val_speed", text="88")
time.sleep(1)

# 调整速度表位置和大小
hud.set_component("speedometer", x=100, y=50, scale=0.8)
time.sleep(1)

# 批量更新，进入警告模式
hud.set_batch({
    "speedometer": {"scale": 1.0, "x": 410, "y": 60},
    "val_speed": {"text": "120"},
    "val_road_name": {"text": "停车检查"}
})
```

### 2. AI 评估示例

```python
from evaluator import HUDEvaluator

# 初始化评估器
evaluator = HUDEvaluator(api_key="your-api-key", model="glm-4.5v")

# 评估 HUD 设计
result = evaluator.evaluate_image("hud_default.png")

# 输出评估结果
print(f"总分: {result['final_weighted_score']}")
print(f"分项得分: {result['scores']}")
print(f"评价理由: {result['reasoning']}")
```

## 结果输出

### 1. 截图文件

- `hud_default.png`：默认 HUD 布局截图
- `hud_warning.png`：警告模式 HUD 布局截图
- `gen_*.png`：遗传算法生成的各代布局截图
- `eval_*.png`：场景测试生成的布局截图

### 2. 优化结果

- `best_hud_layout.json`：遗传算法优化后的最佳布局参数，格式如下：

```json
{
    "speedometer": {"x": 450, "y": 50, "scale": 1.2, "visible": true},
    "left_panel_top": {"x": 100, "y": 80, "scale": 1.0, "visible": true},
    "right_panel_top": {"x": 700, "y": 80, "scale": 1.0, "visible": true},
    "left_panel_bottom": {"x": 100, "y": 220, "scale": 1.0, "visible": true},
    "right_panel_bottom": {"x": 700, "y": 220, "scale": 1.0, "visible": true},
    "separator_layer": {"x": 0, "y": 180, "scale": 1.0, "visible": true}
}
```

## 注意事项

1. **API Key 配置**：使用 AI 评估功能需要配置有效的 OpenAI 或智谱 API Key
2. **前端服务依赖**：控制器、评估器和优化器都依赖于 Flask 前端服务的运行
3. **性能考虑**：遗传算法优化过程中会生成大量截图和 API 请求，可能需要较长时间
4. **浏览器驱动**：确保已正确安装 Playwright 浏览器驱动

## 扩展建议

1. 增加更多的 HUD 组件类型和样式
2. 支持自定义评估指标和权重
3. 实现多目标优化（同时考虑美学和安全性）
4. 增加实时数据模拟功能
5. 支持导出 HUD 设计为其他格式

