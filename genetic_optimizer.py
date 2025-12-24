import random
import json
import time
import copy
import os
from controller import HUDClient
from evaluator import HUDEvaluator

# --- 配置参数 ---
POPULATION_SIZE = 4      # 种群大小 (每代有多少个设计方案)
GENERATIONS = 3          # 迭代代数
MUTATION_RATE = 0.3      # 变异概率
ELITISM_COUNT = 1        # 精英策略：每代保留多少个最好的直接进入下一代

# 画布限制
CANVAS_WIDTH = 1000
CANVAS_HEIGHT = 350

# 定义需要优化的组件及其允许的参数范围
# 格式: ID: { x_range: (min, max), y_range: (min, max), scale_range: (min, max) }
GENE_CONSTRAINTS = {
    "speedometer":        {"x": (300, 600), "y": (20, 150),  "scale": (0.8, 1.5)},
    "left_panel_top":     {"x": (10, 300),  "y": (20, 150),  "scale": (0.8, 1.2)},
    "right_panel_top":    {"x": (600, 900), "y": (20, 150),  "scale": (0.8, 1.2)},
    "left_panel_bottom":  {"x": (10, 300),  "y": (200, 300), "scale": (0.8, 1.2)},
    "right_panel_bottom": {"x": (600, 900), "y": (200, 300), "scale": (0.8, 1.2)},
    # 分割线通常限制在垂直方向移动
    "separator_layer":    {"x": (0, 0),     "y": (150, 250), "scale": (1.0, 1.0)} 
}

class GeneticHUDDesigner:
    def __init__(self):
        self.hud = HUDClient()
        # 请确保环境变量 OPENAI_API_KEY 已设置
        self.evaluator = HUDEvaluator(api_key="77e47a2ce7854edebe2935177dec6189.ex6ZByZr8qMfDePc", model="glm-4.5v") 
        self.best_individual = None
        self.best_score = -1

    def create_random_individual(self):
        """
        初始化一个随机个体（基因）。
        基因本质上是一个包含各组件位置参数的字典。
        """
        individual = {}
        for comp_id, limits in GENE_CONSTRAINTS.items():
            individual[comp_id] = {
                "x": int(random.uniform(*limits["x"])),
                "y": int(random.uniform(*limits["y"])),
                "scale": round(random.uniform(*limits["scale"]), 2),
                "visible": True
            }
        return individual

    def mutate(self, individual):
        """
        变异操作：随机微调某些参数
        """
        new_ind = copy.deepcopy(individual)
        for comp_id, params in new_ind.items():
            if random.random() < MUTATION_RATE:
                limits = GENE_CONSTRAINTS[comp_id]
                
                # 随机选择一个属性进行突变
                mutation_type = random.choice(["x", "y", "scale"])
                
                if mutation_type == "x":
                    shift = random.randint(-50, 50)
                    params["x"] = max(limits["x"][0], min(limits["x"][1], params["x"] + shift))
                elif mutation_type == "y":
                    shift = random.randint(-30, 30)
                    params["y"] = max(limits["y"][0], min(limits["y"][1], params["y"] + shift))
                elif mutation_type == "scale":
                    shift = random.uniform(-0.1, 0.1)
                    params["scale"] = max(limits["scale"][0], min(limits["scale"][1], params["scale"] + shift))
                    params["scale"] = round(params["scale"], 2)
        return new_ind

    def crossover(self, parent1, parent2):
        """
        交叉操作：交换两个父代的组件配置
        """
        child = {}
        for comp_id in GENE_CONSTRAINTS.keys():
            # 50% 概率继承父亲，50% 继承母亲
            if random.random() > 0.5:
                child[comp_id] = copy.deepcopy(parent1[comp_id])
            else:
                child[comp_id] = copy.deepcopy(parent2[comp_id])
        return child

    def evaluate_population(self, population, generation_idx):
        """
        评估种群：渲染 -> 截图 -> VLM打分
        """
        scored_population = []
        
        print(f"\n--- 正在评估第 {generation_idx} 代 (共 {len(population)} 个个体) ---")

        for i, individual in enumerate(population):
            # 1. 应用布局
            # 先重置为默认，防止隐藏属性残留，然后应用新基因
            # self.hud.reset_to_defaults() 
            # time.sleep(0.2)
            self.hud.set_batch(individual)
            time.sleep(1.0) # 等待前端渲染动画完成

            # 2. 截图
            filename = f"gen_{generation_idx}_ind_{i}.png"
            self.hud.save_screenshot(filename)

            # 3. VLM 评分
            # 只有当图片生成成功时才评分
            if os.path.exists(filename):
                print(f"  > 正在让 AI 审视设计: {filename} ...")
                try:
                    eval_result = self.evaluator.evaluate_image(filename)
                    if eval_result:
                        score = eval_result['final_weighted_score']
                        reasoning = eval_result['reasoning']
                        print(f"    [得分: {score}] {reasoning[:50]}...")
                    else:
                        score = 0
                except Exception as e:
                    print(f"    [错误] 评估失败: {e}")
                    score = 0
            else:
                score = 0

            scored_population.append((score, individual, filename))

        # 按分数降序排列
        scored_population.sort(key=lambda x: x[0], reverse=True)
        return scored_population

    def run(self):
        """
        遗传算法主循环
        """
        # 1. 初始化种群
        print(f"初始化种群 (规模: {POPULATION_SIZE})...")
        population = [self.create_random_individual() for _ in range(POPULATION_SIZE)]

        for generation in range(1, GENERATIONS + 1):
            print(f"\n{'='*20} 第 {generation} / {GENERATIONS} 代 {'='*20}")
            
            # 2. 评估当前种群
            scored_pop = self.evaluate_population(population, generation)
            
            # 记录本代最佳
            current_best_score, current_best_ind, best_img = scored_pop[0]
            print(f"\n🏆 第 {generation} 代最佳得分: {current_best_score} (文件: {best_img})")
            
            if current_best_score > self.best_score:
                self.best_score = current_best_score
                self.best_individual = current_best_ind
                # 保存最佳参数到文件
                with open("best_hud_layout.json", "w") as f:
                    json.dump(self.best_individual, f, indent=4)
                print("  -> 已更新全局最佳设计！")

            # 如果是最后一代，不需要繁衍
            if generation == GENERATIONS:
                break

            # 3. 选择 (Selection) - 保留精英
            next_generation = []
            # 精英策略：直接把最好的那几个放入下一代
            for i in range(ELITISM_COUNT):
                next_generation.append(scored_pop[i][1])

            # 4. 交叉与变异 (Crossover & Mutation)
            # 补充剩余的个体
            while len(next_generation) < POPULATION_SIZE:
                # 锦标赛选择：随机选两个，取好的那个作为父母
                def tournament_select():
                    candidates = random.sample(scored_pop, 2)
                    return max(candidates, key=lambda x: x[0])[1]

                parent_a = tournament_select()
                parent_b = tournament_select()

                # 交叉
                child = self.crossover(parent_a, parent_b)
                
                # 变异
                child = self.mutate(child)
                
                next_generation.append(child)

            population = next_generation

        print(f"\n{'='*40}")
        print(f"优化完成！全局最高分: {self.best_score}")
        print(f"最佳参数已保存至 best_hud_layout.json")
        print(f"请查看得分最高的图片。")
        print(f"{'='*40}")

        # 最后展示最佳效果
        if self.best_individual:
            print("正在恢复展示最佳布局...")
            self.hud.set_batch(self.best_individual)

if __name__ == "__main__":
    try:
        optimizer = GeneticHUDDesigner()
        optimizer.run()
    except KeyboardInterrupt:
        print("\n优化被用户中断。")
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()