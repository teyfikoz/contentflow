"""Tests for contentflow schemas and MCP server tools."""
import pytest

# --- Schemas ---

class TestContentflowSchemas:
    def test_generated_content_schema(self):
        from contentflow.schemas import GeneratedContentSchema
        s = GeneratedContentSchema(topic="AI tools", platform="instagram", content="Hello world", tone="engaging", summary="test")
        d = s.model_dump()
        assert d["topic"] == "AI tools"
        assert d["platform"] == "instagram"
        assert d["tone"] == "engaging"

    def test_meta_bundle_schema(self):
        from contentflow.schemas import MetaBundleSchema
        s = MetaBundleSchema(
            title="Best AI Tools",
            description="Top tools for 2026",
            keywords=["ai", "tools"],
            og_title="Best AI Tools 2026",
            og_description="Top tools",
            summary="SEO meta for AI tools",
        )
        d = s.model_dump()
        assert d["title"] == "Best AI Tools"
        assert isinstance(d["keywords"], list)
        assert len(d["keywords"]) == 2

    def test_scheduled_post_schema(self):
        from contentflow.schemas import ScheduledPostSchema
        s = ScheduledPostSchema(
            date="2026-12-05",
            platform="instagram",
            content="Post content here",
            topic="AI",
            hashtags=["#ai", "#tech"],
        )
        d = s.model_dump()
        assert d["date"] == "2026-12-05"
        assert "#ai" in d["hashtags"]

    def test_content_calendar_schema(self):
        from contentflow.schemas import ContentCalendarSchema, ScheduledPostSchema
        post = ScheduledPostSchema(date="2026-12-05", platform="instagram", content="x", topic="AI", hashtags=[])
        cal = ContentCalendarSchema(week=1, platform="instagram", posts=[post], total_posts=1, summary="Week 1")
        d = cal.model_dump()
        assert d["week"] == 1
        assert d["total_posts"] == 1

    def test_ab_variant_schema(self):
        from contentflow.schemas import ABVariantSchema
        v = ABVariantSchema(variant="V1", content="Hook text here", hook="Hook text")
        d = v.model_dump()
        assert d["variant"] == "V1"

    def test_content_score_schema(self):
        from contentflow.schemas import ContentScoreSchema
        s = ContentScoreSchema(overall=8.5, engagement=9.0, readability=8.0, seo=7.5, summary="Good")
        d = s.model_dump()
        assert d["overall"] == 8.5
        assert d["seo"] == 7.5


# --- MCP Tools ---

class TestContentflowMCPTools:
    def test_tools_registered(self):
        from contentflow.mcp_server import mcp
        names = [t.name for t in mcp._tool_manager.list_tools()]
        assert "generate_content" in names
        assert "generate_ab_variants" in names
        assert "plan_calendar" in names
        assert "optimize_seo" in names
        assert "score_content" in names

    def test_generate_content_returns_dict(self):
        from contentflow.mcp_server import generate_content
        r = generate_content("AI automation", platform="linkedin")
        assert isinstance(r, dict)

    def test_generate_ab_variants_returns_variants(self):
        from contentflow.mcp_server import generate_ab_variants
        r = generate_ab_variants("machine learning tips", platform="instagram", n_variants=3)
        assert isinstance(r, dict)

    def test_optimize_seo_returns_dict(self):
        from contentflow.mcp_server import optimize_seo
        r = optimize_seo("Top AI Tools 2026", "This article covers the best AI dev tools.")
        assert isinstance(r, dict)

    def test_score_content_returns_dict(self):
        from contentflow.mcp_server import score_content
        r = score_content("5 ways AI changed my workflow forever #ai #productivity")
        assert isinstance(r, dict)
