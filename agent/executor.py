"""
Executor - 算法调度执行器
"""

from typing import Any, Dict, Optional
import numpy as np

from algorithms import ARE, ExpStrategy, PreferenceRevision, AHP


class Executor:
    """算法执行调度器"""

    # 方法到算法类的映射
    METHOD_MAP = {
        "ahp": AHP,
        "are": ARE,
        "exp_strategy": ExpStrategy,
        "preference_revision": PreferenceRevision,
    }

    def __init__(self):
        self._instances: Dict[str, Any] = {}
        self._execution_history: list = []

    def execute(self, method_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行指定方法

        Args:
            method_id: 方法标识符
            params: 算法参数

        Returns:
            执行结果
        """
        if method_id not in self.METHOD_MAP:
            return {"error": f"Unknown method: {method_id}", "available": list(self.METHOD_MAP.keys())}

        algo_class = self.METHOD_MAP[method_id]

        try:
            # 根据方法类型分别执行
            if method_id == "ahp":
                result = self._execute_ahp(algo_class, params)
            elif method_id == "are":
                result = self._execute_are(algo_class, params)
            elif method_id == "exp_strategy":
                result = self._execute_exp_strategy(algo_class, params)
            elif method_id == "preference_revision":
                result = self._execute_preference_revision(algo_class, params)
            else:
                result = {"error": f"Method '{method_id}' not implemented"}

            self._execution_history.append({"method": method_id, "params": params, "result": result})
            return result

        except Exception as e:
            return {"error": str(e), "method": method_id, "params": params}

    def _execute_ahp(self, algo_class, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行 AHP"""
        criteria = params.get("criteria", [])
        alternatives = params.get("alternatives", [])
        ahp = algo_class(criteria=criteria, alternatives=alternatives)

        # 设置准则层矩阵
        criteria_matrix = params.get("criteria_matrix")
        if criteria_matrix is not None:
            ahp.set_criteria_matrix(np.array(criteria_matrix))

        # 设置各准则下的备选方案矩阵
        alt_matrices = params.get("alternative_matrices", {})
        for criterion, matrix in alt_matrices.items():
            ahp.set_alternative_matrix(criterion, np.array(matrix))

        return ahp.calculate()

    def _execute_are(self, algo_class, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行 ARE"""
        rules = params.get("rules", [])
        are = algo_class(rules=rules)
        data = params.get("data", {})
        return {"result": are.evaluate(data), "rules_applied": len(rules)}

    def _execute_exp_strategy(self, algo_class, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行实验策略"""
        objective = params.get("objective", "")
        constraints = params.get("constraints", {})
        strategy = algo_class(objective=objective, constraints=constraints)

        method = params.get("design_method", "factorial")
        experiments = strategy.generate_strategy(method=method)
        return {"experiments": [exp.__dict__ for exp in experiments], "count": len(experiments)}

    def _execute_preference_revision(self, algo_class, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行偏好修正"""
        initial_weights = params.get("initial_weights")
        threshold = params.get("consistency_threshold", 0.1)
        reviser = algo_class(initial_weights=initial_weights, consistency_threshold=threshold)

        pair_matrix = params.get("pair_matrix")
        if pair_matrix is None:
            return {"error": "pair_matrix is required"}

        target_rankings = params.get("target_rankings")
        return reviser.revise(np.array(pair_matrix), target_rankings)

    def get_history(self) -> list:
        """获取执行历史"""
        return self._execution_history
