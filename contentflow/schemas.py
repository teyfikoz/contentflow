"""Pydantic v2 schemas for ContentFlow — MCP + FastAPI integration."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class ContentScoreSchema(BaseModel):
    overall: float
    engagement: float
    readability: float
    seo: float
    summary: str

    @classmethod
    def from_result(cls, r) -> "ContentScoreSchema":
        return cls(
            overall=float(getattr(r, "overall", 0.0)),
            engagement=float(getattr(r, "engagement", 0.0)),
            readability=float(getattr(r, "readability", 0.0)),
            seo=float(getattr(r, "seo", 0.0)),
            summary=f"Content score: {getattr(r, 'overall', 0.0):.1f}/10",
        )


class GeneratedContentSchema(BaseModel):
    topic: str
    platform: str
    content: str
    tone: str
    score: Optional[ContentScoreSchema] = None
    summary: str


class MetaBundleSchema(BaseModel):
    title: str
    description: str
    keywords: list[str]
    og_title: str
    og_description: str
    summary: str

    @classmethod
    def from_result(cls, r) -> "MetaBundleSchema":
        return cls(
            title=r.title,
            description=r.description,
            keywords=list(r.keywords) if hasattr(r, "keywords") else [],
            og_title=getattr(r, "og_title", r.title),
            og_description=getattr(r, "og_description", r.description),
            summary=f"SEO meta: '{r.title[:50]}' | {len(getattr(r, 'keywords', []))} keywords",
        )


class ScheduledPostSchema(BaseModel):
    date: str
    platform: str
    content: str
    topic: str
    hashtags: list[str]


class ContentCalendarSchema(BaseModel):
    week: int
    platform: str
    posts: list[ScheduledPostSchema]
    total_posts: int
    summary: str


class ABVariantSchema(BaseModel):
    variant: str
    content: str
    hook: str


__all__ = [
    "ContentScoreSchema",
    "GeneratedContentSchema",
    "MetaBundleSchema",
    "ScheduledPostSchema",
    "ContentCalendarSchema",
    "ABVariantSchema",
]
