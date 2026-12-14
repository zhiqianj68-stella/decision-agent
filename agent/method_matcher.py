"""
MethodMatcher - 方法匹配模块
"""

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class MethodCard:
    """方法卡片"""
    method_id: str
    name: str
    description: str = ""
    decision_types: List[str] = field(default_factory=list)
    input_requirements: Dict[str, Any] = field(default_factory=dict)
    output_format: Dict[str, Any] = field(default_factory=dict)
    applicable_scenarios: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)


@dataclass
class MatchResult:
    """匹配结果"""
    method_id: str
    score: float
    match_reasons: List[str] = field(default_factory=list)
    missing_inputs: List[str] = field(default_factory=list)
    confidence: float = 0.0


class MethodMatcher:
    """方法匹配器"""

    def __init__(self, method_cards_path: Optional[str] = None, llm_client: Optional[Any] = None):
        """
        初始化方法匹配器

        Args:
            method_cards_path: 方法卡片 JSON 文件目录路径
            llm_client: LLM 客户端（可选，用于语义匹配）
        """
        self.method_cards: Dict[str, MethodCard] = {}
        self.llm_client = llm_client

        if method_cards_path:
            self._load_method_cards(method_cards_path)
        else:
            # 使用默认内置卡片
            self._init_default_cards()

    def _load_method_cards(self, path: str) -> None:
        """从目录加载方法卡片"""
        import os
        if not os.path.isdir(path):
            return
        for filename in os.listdir(path):
            if filename.endswith(".json"):
                filepath = os.path.join(path, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    card = MethodCard(
                        method_id=data.get("method_id", filename.replace(".json", "")),
                        name=data.get("name", ""),
                        description=data.get("description", ""),
                        decision_types=data.get("decision_types", []),
                        input_requirements=data.get("input_requirements", {}),
                        output_format=data.get("output_format", {}),
                        applicable_scenarios=data.get("applicable_scenarios", []),
                        limitations=data.get("limitations", []),
                    )
                    self.method_cards[card.method_id] = card

    def _init_default_cards(self) -> None:
        """初始化默认方法卡片"""
        defaults = [
            MethodCard(
                method_id="ahp",
                name="层次分析法",
                description="Analytical Hierarchy Process, 基于成对比较的多准则决策方法",
                decision_types=["ranking", "selection"],
                input_requirements={
                    "criteria": "准则列表",
                    "alternatives": "备选方案列表",
                    "pairwise_matrix": "成对比较矩阵",
                },
                applicable_scenarios=["多准则决策", "权重分配", "优先级排序"],
                limitations=["需要专家判断", "CR > 0.1 时需修正"],
            ),
            MethodCard(
                method_id="are",
                name="分析规则引擎",
                description="基于规则的决策引擎，适用于结构化决策逻辑",
                decision_types=["classification", "ranking"],
                input_requirements={
                    "rules": "规则集",
                    "data": "待评估数据",
                },
                applicable_scenarios=["规则判断", "条件分类", "自动决策"],
                limitations=["需要预先定义规则", "灵活性有限"],
            ),
            MethodCard(
                method_id="exp_strategy",
                name="实验策略",
                description="实验设计与策略生成",
                decision_types=["classification"],
                input_requirements={
                    "objective": "实验目标",
                    "parameters": "参数空间",
                    "constraints": "约束条件",
                },
                applicable_scenarios=["实验设计", "参数搜索", "策略优化"],
                limitations=["依赖参数空间定义"],
            ),
            MethodCard(
                method_id="preference_revision",
                name="偏好修正",
                description="修正不一致的成对比较矩阵",
                decision_types=["ranking", "selection"],
                input_requirements={
                    "pairwise_matrix": "原始矩阵",
                    "target_rankings": "目标排名（可选）",
                },
                applicable_scenarios=["AHP 一致性修正", "偏好调整"],
                limitations=["需要初始矩阵"],
            ),
        ]
        for card in defaults:
            self.method_cards[card.method_id] = card

    def match(self, requirement: Any, top_k: int = 3) -> List[MatchResult]:
        """
        根据需求匹配合适的方法

        Args:
            requirement: ParsedRequirement 对象
            top_k: 返回前 k 个最佳匹配

        Returns:
            匹配结果列表，按分数降序排列
        """
        results: List[MatchResult] = []

        for method_id, card in self.method_cards.items():
            score = 0.0
            reasons: List[str] = []

            # 1. 决策类型匹配 (权重 0.4)
            if requirement.decision_type in card.decision_types:
                score += 0.4
                reasons.append(f"决策类型匹配: {requirement.decision_type}")

            # 2. 显式指定方法 (权重 0.5)
            if requirement.target_method == method_id:
                score += 0.5
                reasons.append("用户显式指定该方法")

            # 3. 输入需求匹配 (权重 0.3)
            missing = []
            for key in card.input_requirements:
                value = getattr(requirement, key, None)
                if value is None or (isinstance(value, (list, dict)) and len(value) == 0):
                    missing.append(key)
            input_score = max(0, 0.3 * (1 - len(missing) / max(1, len(card.input_requirements))))
            score += input_score
            results.append(
                MatchResult(
                    method_id=method_id,
                    score=score,
                    match_reasons=reasons,
                    missing_inputs=missing,
                    confidence=min(1.0, score),
                )
            )

        # 按分数降序排序
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    def get_method_card(self, method_id: str) -> Optional[MethodCard]:
        """获取指定方法的卡片"""
        return self.method_cards.get(method_id)
