"""
AHP - 层次分析法测试
"""

import sys
import os
import numpy as np

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algorithms import AHP


def test_simple_ahp():
    """测试简单 AHP 计算"""
    ahp = AHP(
        criteria=["价格", "质量", "交付"],
        alternatives=["供应商A", "供应商B", "供应商C"]
    )

    # 准则层成对比较矩阵
    # 价格比质量稍重要(3), 价格比交付稍重要(2), 质量比交付相当(1)
    criteria_matrix = np.array([
        [1, 3, 2],
        [1/3, 1, 1],
        [1/2, 1, 1]
    ])
    ahp.set_criteria_matrix(criteria_matrix)

    # 各准则下的备选方案矩阵
    ahp.set_alternative_matrix("价格", np.array([
        [1, 2, 5],
        [1/2, 1, 3],
        [1/5, 1/3, 1]
    ]))

    ahp.set_alternative_matrix("质量", np.array([
        [1, 1/3, 1/5],
        [3, 1, 1/2],
        [5, 2, 1]
    ]))

    ahp.set_alternative_matrix("交付", np.array([
        [1, 3, 1/2],
        [1/3, 1, 1/4],
        [2, 4, 1]
    ]))

    result = ahp.calculate()

    print("准则权重:", result.get("criteria_weights"))
    print("准则层 CR:", result.get("criteria_cr"))
    print("最终得分:", result.get("final_scores"))
    print("排名:", result.get("ranking"))

    # 检查一致性比率
    assert result.get("criteria_cr", 1) < 0.1, "一致性比率过高"
    assert len(result.get("ranking", [])) == 3, "排名数量不正确"

    print("✅ test_simple_ahp passed")


def test_random_matrix():
    """测试随机矩阵生成"""
    ahp = AHP()
    matrix = ahp.generate_random_matrix(4)

    # 检查对称性
    for i in range(4):
        for j in range(4):
            if i != j:
                assert abs(matrix[i, j] * matrix[j, i] - 1.0) < 1e-10, \
                    f"矩阵不对称: [{i},{j}] * [{j},{i}] = {matrix[i,j] * matrix[j,i]}"
        assert matrix[i, i] == 1.0, f"对角线元素不为1: [{i},{i}]"

    print("✅ test_random_matrix passed")


def test_consistency():
    """测试完全一致的矩阵"""
    ahp = AHP(criteria=["A", "B", "C"], alternatives=[])

    # 构造完全一致的矩阵
    consistent_matrix = np.array([
        [1, 2, 4],
        [0.5, 1, 2],
        [0.25, 0.5, 1]
    ])
    ahp.set_criteria_matrix(consistent_matrix)
    result = ahp.calculate()

    # 完全一致的矩阵 CR 应该接近 0
    cr = result.get("criteria_cr", 1)
    print(f"完全一致矩阵 CR: {cr:.6f}")
    assert cr < 0.01, f"完全一致矩阵的 CR 应该接近 0, 实际为 {cr}"

    print("✅ test_consistency passed")


if __name__ == "__main__":
    test_simple_ahp()
    test_random_matrix()
    test_consistency()
    print("\n🎉 所有 AHP 测试通过!")
