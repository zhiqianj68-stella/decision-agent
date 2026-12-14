"""
Settings - 项目配置
"""

import os
from pathlib import Path

# ============ 路径配置 ============
PROJECT_ROOT = Path(__file__).parent.parent.resolve()

PAPERS_DIR = PROJECT_ROOT / "papers"
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"
METHOD_CARDS_DIR = KNOWLEDGE_BASE_DIR / "methods"
DATA_DIR = PROJECT_ROOT / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# ============ LLM 配置 ============
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")  # none / openai / azure / custom
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))

# ============ 算法配置 ============
# AHP 一致性阈值
AHP_CONSISTENCY_THRESHOLD = 0.1

# PreferenceRevision 默认阈值
DEFAULT_PREFERENCE_REVISION_THRESHOLD = 0.1

# ============ 日志配置 ============
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR = PROJECT_ROOT / "logs"

# ============ 其他配置 ============
MAX_RECOMMENDATIONS = 5  # 最大推荐方法数量
DEFAULT_TOP_K = 3        # 方法匹配默认返回数量


def ensure_dirs() -> None:
    """确保必要目录存在"""
    for d in [PAPERS_DIR, KNOWLEDGE_BASE_DIR, METHOD_CARDS_DIR, DATA_RAW_DIR, DATA_PROCESSED_DIR, LOG_DIR]:
        d.mkdir(parents=True, exist_ok=True)
