"""
AHP - Analytical Hierarchy Process
层次分析法实现
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np


class AHP:
    """层次分析法 (Analytical Hierarchy Process)"""

    def __init__(self, criteria: Optional[List[str]] = None, alternatives: Optional[List[str]] = None):
        """
        初始化 AHP

        Args:
            criteria: 准则列表
            alternatives: 备选方案列表
        """
        self.criteria = criteria or []
        self.alternatives = alternatives or []
        self.criteria_matrix: Optional[np.ndarray] = None
        self.alternative_matrices: Dict[str, np.ndarray] = {}
        self.criteria_weights: Optional[np.ndarray] = None
        self.alternative_weights: Dict[str, np.ndarray] = {}
        self.final_scores: Optional[np.ndarray] = None

    def set_criteria_matrix(self, matrix: np.ndarray) -> None:
        """设置准则层成对比较矩阵"""
        self.criteria_matrix = np.array(matrix, dtype=float)

    def set_alternative_matrix(self, criterion: str, matrix: np.ndarray) -> None:
        """设置某准则下的备选方案成对比较矩阵"""
        self.alternative_matrices[criterion] = np.array(matrix, dtype=float)

    def calculate(self) -> Dict[str, Any]:
        """
        执行 AHP 计算

        Returns:
            包含各层权重、一致性指标和最终得分的字典
        """
        results = {}

        # 计算准则层权重
        if self.criteria_matrix is not None:
            self.criteria_weights = self._eigenvector_method(self.criteria_matrix)
            cr = self._consistency_ratio(self.criteria_matrix, self.criteria_weights)
            results["criteria_weights"] = dict(zip(self.criteria, self.criteria_weights.tolist()))
            results["criteria_cr"] = cr

        # 计算各准则下备选方案权重
        n_alt = len(self.alternatives)
        weighted_scores = np.zeros(n_alt)

        for criterion, matrix in self.alternative_matrices.items():
            weights = self._eigenvector_method(matrix)
            self.alternative_weights[criterion] = weights
            cr = self._consistency_ratio(matrix, weights)

            # 加权汇总
            if self.criteria_weights is not None:
                idx = self.criteria.index(criterion)
                weighted_scores += weights * self.criteria_weights[idx]

            results[f"alt_weights_{criterion}"] = dict(zip(self.alternatives, weights.tolist()))
            results[f"alt_cr_{criterion}"] = cr

        # 最终得分
        if np.any(weighted_scores > 0):
            self.final_scores = weighted_scores / weighted_scores.sum()
            results["final_scores"] = dict(zip(self.alternatives, self.final_scores.tolist()))
            results["ranking"] = sorted(
                self.alternatives,
                key=lambda a: results["final_scores"][a],
                reverse=True,
            )

        return results

    def _eigenvector_method(self, matrix: np.ndarray) -> np.ndarray:
        """特征向量法计算权重"""
        eigenvalues, eigenvectors = np.linalg.eig(matrix)
        max_idx = np.argmax(np.real(eigenvalues))
        weights = np.real(eigenvectors[:, max_idx])
        return weights / weights.sum()

    def _consistency_ratio(self, matrix: np.ndarray, weights: np.ndarray) -> float:
        """计算一致性比率"""
        n = matrix.shape[0]
        if n <= 1:
            return 0.0

        aw = matrix @ weights
        lambda_max = (aw / weights).mean()
        ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0

        ri_values = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
        ri = ri_values.get(n, 1.49)

        return ci / ri if ri != 0 else 0.0

    def generate_random_matrix(self, size: int) -> np.ndarray:
        """
        生成随机一致的成对比较矩阵（测试用）

        Args:
            size: 矩阵维度

        Returns:
            随机成对比较矩阵
        """
        matrix = np.eye(size)
        for i in range(size):
            for j in range(i + 1, size):
                # 使用 1-9 标度
                val = np.random.randint(1, 10)
                if np.random.random() > 0.5:
                    val = 1 / val
                matrix[i, j] = val
                matrix[j, i] = 1.0 / val
        return matrix
