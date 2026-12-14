"""
RequirementParser - 用户需求理解模块
"""

import json
import re
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional


@dataclass
class ParsedRequirement:
    """解析后的需求结构"""
    raw_input: str
    decision_type: str = ""          # 决策类型: ranking / selection / classification
    criteria: List[str] = field(default_factory=list)  # 决策准则
    alternatives: List[str] = field(default_factory=list)  # 备选方案
    constraints: Dict[str, Any] = field(default_factory=dict)  # 约束条件
    target_method: Optional[str] = None  # 指定的方法
    confidence: float = 0.0          # 解析置信度
    extracted_params: Dict[str, Any] = field(default_factory=dict)  # 额外参数

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


class RequirementParser:
    """用户需求解析器"""

    # 决策类型关键词映射
    DECISION_KEYWORDS = {
        "ranking": ["排名", "排序", "ranking", "order", "rank"],
        "selection": ["选择", "筛选", "推荐", "selection", "choose", "select"],
        "classification": ["分类", "归类", "classification", "categorize", "group"],
    }

    # 方法关键词映射
    METHOD_KEYWORDS = {
        "ahp": ["ahp", "层次分析"],
        "are": ["are", "规则引擎", "rule"],
        "exp_strategy": ["实验设计", "exp", "experiment", "策略"],
        "preference_revision": ["偏好修正", "preference", "revision"],
    }

    def __init__(self, llm_client: Optional[Any] = None, prompt_template: Optional[str] = None):
        """
        初始化需求解析器

        Args:
            llm_client: LLM 客户端（可选，用于增强解析）
            prompt_template: 提示词模板
        """
        self.llm_client = llm_client
        self.prompt_template = prompt_template

    def parse(self, user_input: str) -> ParsedRequirement:
        """
        解析用户输入，提取结构化需求

        Args:
            user_input: 用户原始输入文本

        Returns:
            ParsedRequirement 解析结果
        """
        requirement = ParsedRequirement(raw_input=user_input)

        # 规则基础解析
        requirement.decision_type = self._detect_decision_type(user_input)
        requirement.target_method = self._detect_method(user_input)
        requirement.criteria = self._extract_criteria(user_input)
        requirement.alternatives = self._extract_alternatives(user_input)
        requirement.constraints = self._extract_constraints(user_input)
        requirement.confidence = self._estimate_confidence(requirement)

        # 如果有 LLM 客户端，可以增强解析
        if self.llm_client is not None:
            try:
                requirement = self._enhance_with_llm(requirement, user_input)
            except Exception:
                pass  # LLM 增强失败时使用规则解析结果

        return requirement

    def _detect_decision_type(self, text: str) -> str:
        """检测决策类型"""
        text_lower = text.lower()
        for dtype, keywords in self.DECISION_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in text_lower:
                    return dtype
        return ""

    def _detect_method(self, text: str) -> Optional[str]:
        """检测用户是否指定了方法"""
        text_lower = text.lower()
        for method, keywords in self.METHOD_KEYWORDS.items():
            for kw in keywords:
                if kw.lower() in text_lower:
                    return method
        return None

    def _extract_criteria(self, text: str) -> List[str]:
        """提取决策准则"""
        criteria = []
        # 常见准则关键词模式
        patterns = [
            r"[\u4e00-\u9fff]+(?:性|度|率|力|值|数)",
            r"(?:考虑|根据|基于)([^，。、\s]+)",
        ]
        for pattern in patterns:
            matches = re.findall(pattern, text)
            criteria.extend(matches)
        return list(set(criteria))[:10]  # 去重，最多10个

    def _extract_alternatives(self, text: str) -> List[str]:
        """提取备选方案"""
        alternatives = []
        # 简单分句提取
        clauses = re.split(r"[，,、;；\n]", text)
        for clause in clauses:
            clause = clause.strip()
            if 2 <= len(clause) <= 20 and not any(
                kw in clause for kw in ["因为", "由于", "考虑", "根据", "基于"]
            ):
                alternatives.append(clause)
        return list(set(alternatives))[:10]

    def _extract_constraints(self, text: str) -> Dict[str, Any]:
        """提取约束条件"""
        constraints = {}
        # 数值约束
        num_pattern = r"(\d+(?:\.\d+)?)\s*(?:以上|以下|以内|以上|超过|至少|最多|min|max|>=|<=)"
        matches = re.findall(num_pattern, text)
        if matches:
            constraints["numeric_values"] = matches

        # 关键词约束
        if "时间" in text or "time" in text.lower():
            constraints["has_time_constraint"] = True
        if "成本" in text or "cost" in text.lower():
            constraints["has_cost_constraint"] = True

        return constraints

    def _estimate_confidence(self, req: ParsedRequirement) -> float:
        """估算解析置信度"""
        score = 0.0
        if req.decision_type:
            score += 0.25
        if req.target_method:
            score += 0.25
        if req.criteria:
            score += 0.25
        if req.alternatives:
            score += 0.25
        return score

    def _enhance_with_llm(self, req: ParsedRequirement, raw: str) -> ParsedRequirement:
        """使用 LLM 增强解析（占位实现）"""
        # TODO: 实现 LLM 增强解析
        return req
