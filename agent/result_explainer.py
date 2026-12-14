"""
ResultExplainer - 结果解释模块
"""

import json
from typing import Any, Dict, List, Optional


class ResultExplainer:
    """结果解释器"""

    def __init__(self, llm_client: Optional[Any] = None, template: Optional[str] = None):
        """
        初始化结果解释器

        Args:
            llm_client: LLM 客户端（可选，用于生成自然语言解释）
            template: 解释模板
        """
        self.llm_client = llm_client
        self.template = template or self._default_template()

    def explain(self, result: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> str:
        """
        生成结果解释

        Args:
            result: 算法执行结果
            context: 上下文信息（如用户需求）

        Returns:
            人类可读的解释文本
        """
        explanations = []

        # 错误情况
        if "error" in result:
            return f"❌ 执行出错: {result['error']}"

        # 根据结果类型分别解释
        if "final_scores" in result:
            explanations.append(self._explain_ahp(result, context))
        elif "result" in result and "rules_applied" in result:
            explanations.append(self._explain_are(result, context))
        elif "revised" in result:
            explanations.append(self._explain_preference_revision(result, context))
        elif "experiments" in result:
            explanations.append(self._explain_exp_strategy(result, context))
        else:
            explanations.append(self._explain_generic(result))

        # 如果有 LLM，尝试生成更自然的解释
        if self.llm_client is not None:
            try:
                llm_explanation = self._enhance_with_llm(result, explanations, context)
                if llm_explanation:
                    explanations = [llm_explanation]
            except Exception:
                pass

        return "\n".join(explanations)

    def _explain_ahp(self, result: Dict[str, Any], context: Optional[Dict]) -> str:
        """解释 AHP 结果"""
        lines = ["## 📊 AHP 层次分析结果\n"]

        # 准则权重
        if "criteria_weights" in result:
            lines.append("**准则权重:**")
            for name, weight in result["criteria_weights"].items():
                bar = "█" * int(weight * 20)
                lines.append(f"  {name}: {weight:.4f} {bar}")

        # 一致性比率
        if "criteria_cr" in result:
            cr = result["criteria_cr"]
            status = "✅ 通过" if cr < 0.1 else "⚠️ 需检查"
            lines.append(f"\n**准则层一致性比率 (CR):** {cr:.4f} {status}")

        # 最终得分和排名
        if "final_scores" in result:
            lines.append("\n**最终得分:**")
            sorted_alternatives = sorted(result["final_scores"].items(), key=lambda x: x[1], reverse=True)
            for rank, (name, score) in enumerate(sorted_alternatives, 1):
                bar = "█" * int(score * 20)
                lines.append(f"  #{rank} {name}: {score:.4f} {bar}")

        if "ranking" in result:
            lines.append(f"\n**推荐顺序:** {' → '.join(result['ranking'])}")

        return "\n".join(lines)

    def _explain_are(self, result: Dict[str, Any], context: Optional[Dict]) -> str:
        """解释 ARE 结果"""
        lines = ["## 🔍 规则引擎分析结果\n"]
        lines.append(f"**匹配规则数:** {result.get('rules_applied', 0)}")
        lines.append(f"**判定结果:** {json.dumps(result.get('result', {}), ensure_ascii=False, indent=2)}")
        return "\n".join(lines)

    def _explain_preference_revision(self, result: Dict[str, Any], context: Optional[Dict]) -> str:
        """解释偏好修正结果"""
        lines = ["## ⚙️ 偏好修正结果\n"]
        lines.append(f"**初始权重:** {result.get('initial_weights')}")
        lines.append(f"**初始一致性比率:** {result.get('consistency_ratio', 0):.4f}")

        if result.get("revised"):
            lines.append("✅ **已进行修正**")
            lines.append(f"**修正后权重:** {result.get('revised_weights')}")
            lines.append(f"**修正后一致性比率:** {result.get('new_consistency_ratio', 0):.4f}")
        else:
            lines.append("✅ 无需修正，一致性已满足要求")

        return "\n".join(lines)

    def _explain_exp_strategy(self, result: Dict[str, Any], context: Optional[Dict]) -> str:
        """解释实验策略结果"""
        lines = ["## 🧪 实验策略\n"]
        lines.append(f"**生成实验数:** {result.get('count', 0)}")
        experiments = result.get("experiments", [])
        for i, exp in enumerate(experiments, 1):
            lines.append(f"\n  实验 #{i}: {exp.get('name', f'experiment_{i}')}")
            if exp.get("description"):
                lines.append(f"    {exp['description']}")
        return "\n".join(lines)

    def _explain_generic(self, result: Dict[str, Any]) -> str:
        """通用结果解释"""
        return f"## 📋 执行结果\n\n```\n{json.dumps(result, ensure_ascii=False, indent=2)}\n```"

    def _enhance_with_llm(self, result: Dict, base_explanations: List[str], context: Optional[Dict]) -> Optional[str]:
        """使用 LLM 增强解释"""
        # TODO: 实现 LLM 增强
        return None

    @staticmethod
    def _default_template() -> str:
        return """请根据以下分析结果，用通俗易懂的语言解释其含义：

分析结果: {result}
上下文: {context}

请包含：
1. 核心结论
2. 关键数字解读
3. 建议或注意事项
"""
