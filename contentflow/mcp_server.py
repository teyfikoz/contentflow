"""FastMCP server for ContentFlow — exposes content generation to LLM agents."""
from __future__ import annotations

from typing import Optional

from mcp.server.fastmcp import FastMCP

from . import ContentGenerator, ContentCalendar, SEOOptimizer, __version__
from .schemas import GeneratedContentSchema, MetaBundleSchema, ContentCalendarSchema, ABVariantSchema

mcp = FastMCP(
    "ContentFlow",
    instructions=(
        f"ContentFlow v{__version__} — AI marketing content generator. "
        "Tools: generate social media content, plan content calendars, "
        "optimize SEO meta tags, create A/B variants."
    ),
)

_gen = ContentGenerator()
_cal = ContentCalendar()
_seo = SEOOptimizer()


@mcp.tool()
def generate_content(
    topic: str,
    platform: str = "instagram",
    tone: str = "engaging",
) -> dict:
    """
    Generate marketing content for a topic and platform.

    Args:
        topic: Content topic or keyword
        platform: 'instagram' | 'linkedin' | 'twitter' | 'facebook' | 'tiktok'
        tone: 'engaging' | 'professional' | 'humorous' | 'inspirational'

    Returns:
        GeneratedContentSchema with content text and quality score
    """
    try:
        content = _gen.generate(topic, platform=platform, tone=tone)
        score = _gen.score_content(content, platform=platform)
        return GeneratedContentSchema(
            topic=topic,
            platform=platform,
            content=content,
            tone=tone,
            summary=f"{platform} post for '{topic}' (tone: {tone})",
        ).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def generate_ab_variants(
    topic: str,
    platform: str = "instagram",
    n_variants: int = 3,
) -> dict:
    """
    Generate A/B test variants for a content topic.

    Args:
        topic: Content topic
        platform: Target platform
        n_variants: Number of variants to generate (2–5)

    Returns:
        List of content variants for A/B testing
    """
    try:
        variants = _gen.generate_ab_variants(topic, platform=platform, n_variants=n_variants)
        result = []
        for i, v in enumerate(variants):
            if isinstance(v, str):
                result.append(ABVariantSchema(
                    variant=f"V{i+1}", content=v, hook=v[:80],
                ).model_dump())
            else:
                result.append(ABVariantSchema(
                    variant=f"V{i+1}",
                    content=str(getattr(v, "content", v)),
                    hook=str(getattr(v, "hook", str(v)[:80])),
                ).model_dump())
        return {"topic": topic, "platform": platform, "variants": result}
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def plan_calendar(
    topics: list[str],
    platform: str = "instagram",
    week: int = 1,
) -> dict:
    """
    Plan a content calendar week for given topics.

    Args:
        topics: List of content topics for the week
        platform: Target platform
        week: Week number (1-52)

    Returns:
        ContentCalendarSchema with scheduled posts per day
    """
    try:
        calendar_week = _cal.plan_week(topics, platform=platform, week=week)
        posts = []
        for post in getattr(calendar_week, "posts", []):
            posts.append({
                "date": str(getattr(post, "date", "")),
                "platform": str(getattr(post, "platform", platform)),
                "content": str(getattr(post, "content", "")),
                "topic": str(getattr(post, "topic", "")),
                "hashtags": list(getattr(post, "hashtags", [])),
            })
        return {
            "week": week,
            "platform": platform,
            "posts": posts,
            "total_posts": len(posts),
            "summary": f"Week {week}: {len(posts)} posts planned on {platform}",
        }
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def optimize_seo(
    title: str,
    content: str,
    target_keywords: Optional[list[str]] = None,
) -> dict:
    """
    Optimize SEO meta tags for a page title and content.

    Args:
        title: Page or post title
        content: Page content (first 1000 chars used for analysis)
        target_keywords: Optional list of target keywords

    Returns:
        MetaBundleSchema with optimized title, description, og tags, keywords
    """
    try:
        result = _seo.optimize(title, content[:1000], keywords=target_keywords or [])
        return MetaBundleSchema.from_result(result).model_dump()
    except Exception as exc:
        return {"error": str(exc)}


@mcp.tool()
def score_content(content: str, platform: str = "instagram") -> dict:
    """
    Score existing content for engagement, readability, and SEO.

    Args:
        content: Content text to score
        platform: Platform context for scoring

    Returns:
        Dict with overall, engagement, readability, and SEO scores (0-10)
    """
    try:
        result = _gen.score_content(content, platform=platform)
        return {
            "overall": float(getattr(result, "overall", 0.0)),
            "engagement": float(getattr(result, "engagement", 0.0)),
            "readability": float(getattr(result, "readability", 0.0)),
            "seo": float(getattr(result, "seo", 0.0)),
            "summary": str(result),
        }
    except Exception as exc:
        return {"error": str(exc)}


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
