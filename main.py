"""
Paper Decision Agent - 主入口

多准则决策 Agent，支持从论文知识库中选择合适的算法方法，
理解用户需求并执行相应的决策分析。
"""

import sys
import os

# 确保项目根目录在 Python 路径中
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from agent import RequirementParser, MethodMatcher, Executor, ResultExplainer
from config.settings import METHOD_CARDS_DIR


def demo_workflow():
    """演示完整工作流程"""
    print("=" * 60)
    print("📋 Paper Decision Agent - 演示")
    print("=" * 60)

    # 示例：用户输入
    user_input = "我需要对三个供应商进行排名，考虑价格、质量和交付三个准则"
    print(f"\n👤 用户输入: {user_input}")

    # Step 1: 需求解析
    print("\n📝 Step 1: 解析用户需求")
    parser = RequirementParser()
    requirement = parser.parse(user_input)
    print(f"  决策类型: {requirement.decision_type}")
    print(f"  候选方案: {requirement.alternatives}")
    print(f"  决策准则: {requirement.criteria}")
    print(f"  置信度: {requirement.confidence}")

    # Step 2: 方法匹配
    print("\n🔍 Step 2: 匹配合适的方法")
    matcher = MethodMatcher(method_cards_path=str(METHOD_CARDS_DIR))
    matches = matcher.match(requirement, top_k=3)
    for i, m in enumerate(matches, 1):
        print(f"  #{i} {m.method_id}: score={m.score:.2f}, reasons={m.match_reasons}")

    # Step 3: 执行算法 (以 AHP 为例)
    print("\n⚙️ Step 3: 执行算法")
    executor = Executor()

    # 构建 AHP 示例参数
    import numpy as np
    ahp_params = {
        "criteria": ["价格", "质量", "交付"],
        "alternatives": ["供应商A", "供应商B", "供应商C"],
        "criteria_matrix": [
            [1, 3, 2],
            [1/3, 1, 1],
            [1/2, 1, 1]
        ],
        "alternative_matrices": {
            "价格": [
                [1, 2, 5],
                [1/2, 1, 3],
                [1/5, 1/3, 1]
            ],
            "质量": [
                [1, 1/3, 1/5],
                [3, 1, 1/2],
                [5, 2, 1]
            ],
            "交付": [
                [1, 3, 1/2],
                [1/3, 1, 1/4],
                [2, 4, 1]
            ]
        }
    }

    result = executor.execute("ahp", ahp_params)

    # Step 4: 结果解释
    print("\n📊 Step 4: 解释结果")
    explainer = ResultExplainer()
    explanation = explainer.explain(result)
    print(explanation)

    print("\n" + "=" * 60)
    print("✅ 演示完成")
    print("=" * 60)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_workflow()
    else:
        print("Paper Decision Agent")
        print("用法: python main.py --demo  (运行演示)")
        print("      python -m tests.test_ahp  (运行 AHP 测试)")
        print("      python -m tests.test_are  (运行 ARE 测试)")
