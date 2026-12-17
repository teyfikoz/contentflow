"""
ContentFlow v1.3.0 — Multi-platform AI marketing content generator with A/B testing + ML engagement prediction.
"""

__version__ = "1.3.1"

from .calendar import ContentCalendar, ContentWeek, ScheduledPost
from .generator import ContentGenerator, ContentScore
from .seo import MetaBundle, SEOOptimizer

__all__ = [
    "ContentGenerator",
    "ContentScore",
    "ContentCalendar",
    "ContentWeek",
    "ScheduledPost",
    "SEOOptimizer",
    "MetaBundle",
]
