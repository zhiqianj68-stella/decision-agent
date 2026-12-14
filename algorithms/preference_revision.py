"""
PreferenceRevision - 偏好修正算法
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np


class PreferenceRevision:
    """偏好修正算法"""

    def __init__(
        self,
        initial_weights: Optional[List[float]] = None,
        consistency_threshold: float = 0.1,
    ):
        """
        初始化偏好修正

        Args:
            initial_weights: 初始权重向量
            consistency_threshold: 一致性阈值 (默认 0.1, 对应 AHP CR < 0.1)
        """
        self.initial_weights = initial_weights
        self.weights = initial_weights.copy() if initial_weights else None
        self.consistency_threshold = consistency_threshold
        self.history: List[Dict[str, Any]] = []

    def revise(
        self,
        pair_matrix: np.ndarray,
        target_rankings: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        根据目标排名修正权重

        Args:
            pair_matrix: 成对比较矩阵
            target_rankings: 期望的排名顺序

        Returns:
            修正结果，包含新权重和一致性指标
        """
        current_weights = self._compute_weights(pair_matrix)
        consistency_ratio = self._compute_consistency(pair_matrix, current_weights)

        result = {
            "initial_weights": current_weights.tolist(),
            "consistency_ratio": consistency_ratio,
            "revised": False,
            "revised_weights": None,
        }

        # 如果一致性超标或有目标排名，则进行修正
        if consistency_ratio > self.consistency_threshold or target_rankings:
            revised_matrix = self._revise_matrix(pair_matrix, current_weights, target_rankings)
            revised_weights = self._compute_weights(revised_matrix)
            new_cr = self._compute_consistency(revised_matrix, revised_weights)

            result["revised"] = True
            result["revised_weights"] = revised_weights.tolist()
            result["new_consistency_ratio"] = new_cr
            self.weights = revised_weights.tolist()
        else:
            self.weights = current_weights.tolist()

        self.history.append(result)
        return result

    def _compute_weights(self, matrix: np.ndarray) -> np.ndarray:
        """从成对比较矩阵计算权重 (特征向量法)"""
        eigenvalues, eigenvectors = np.linalg.eig(matrix)
        max_idx = np.argmax(np.real(eigenvalues))
        weights = np.real(eigenvectors[:, max_idx])
        return weights / weights.sum()

    def _compute_consistency(self, matrix: np.ndarray, weights: np.ndarray) -> float:
        """计算一致性比率 CR"""
        n = matrix.shape[0]
        if n <= 1:
            return 0.0

        # 计算 λ_max
        aw = matrix @ weights
        lambda_max = (aw / weights).mean()

        # 一致性指标 CI
        ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0

        # 随机一致性指标 RI
        ri_values = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
        ri = ri_values.get(n, 1.49)

        return ci / ri if ri != 0 else 0.0

    def _revise_matrix(
        self,
        matrix: np.ndarray,
        current_weights: np.ndarray,
        target_rankings: Optional[List[int]],
    ) -> np.ndarray:
        """修正成对比较矩阵"""
        revised = matrix.copy()

        if target_rankings:
            n = len(target_rankings)
            # 根据目标排名重新计算比较值
            for i in range(n):
                for j in range(i + 1, n):
                    rank_i = target_rankings[i]
                    rank_j = target_rankings[j]
                    if rank_i < rank_j:
                        revised[i, j] = max(matrix[i, j], 1.0)
                        revised[j, i] = 1.0 / revised[i, j]
                    else:
                        revised[i, j] = min(matrix[i, j], 1.0)
                        revised[j, i] = 1.0 / revised[i, j]

        return revised
