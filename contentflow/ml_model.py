"""
ContentFlow ML Model — Engagement Score Predictor
Lazy-loads ONNX model from HuggingFace Hub.
Predicts content engagement score (0-100) across Instagram, LinkedIn, Twitter, Facebook, TikTok.
"""
from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

HF_REPO = "teyfikoz/contentflow-engagement-model"
CACHE_DIR = Path.home() / ".cache" / "contentflow"
PLATFORMS = ["instagram", "linkedin", "twitter", "facebook", "tiktok"]
CONTENT_TYPES = ["image", "video", "text", "carousel", "reel"]

# Rule-based fallback
_PLATFORM_BASE = {"tiktok": 45, "instagram": 38, "linkedin": 30, "twitter": 25, "facebook": 20}
_CONTENT_BASE  = {"reel": 10, "carousel": 8, "video": 6, "image": 4, "text": 2}


def _rule_based_predict(platform: str, content_type: str, word_count: int = 150,
                        has_hashtag: bool = True, has_emoji: bool = True,
                        post_hour: int = 19, has_cta: bool = True) -> dict:
    score = _PLATFORM_BASE.get(platform, 25)
    score += _CONTENT_BASE.get(content_type, 3)
    score += 8 if has_hashtag else 0
    score += 5 if has_emoji else 0
    score += 7 if has_cta else 0
    score += 10 if 18 <= post_hour <= 21 else 0
    score -= abs(word_count - 150) * 0.05
    return {"engagement_score": round(max(0, min(100, score)), 1), "source": "rule_based"}


class EngagementModelLoader:
    """
    Lazy-loads the ContentFlow engagement prediction model from HuggingFace Hub.
    Falls back gracefully to rule-based scoring.
    """

    def __init__(self):
        self._session = None
        self._loaded = False

    def _try_load(self) -> bool:
        if self._loaded:
            return self._session is not None
        try:
            import onnxruntime as ort
            from huggingface_hub import hf_hub_download
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path = hf_hub_download(repo_id=HF_REPO, filename="engagement_model.onnx",
                                   cache_dir=str(CACHE_DIR))
            self._session = ort.InferenceSession(path)
            self._loaded = True
            return True
        except Exception as e:
            logger.debug(f"ContentFlow ML model unavailable: {e}")
            self._loaded = True
            return False

    def predict(self, platform: str = "instagram", content_type: str = "image",
                word_count: int = 150, has_hashtag: bool = True, has_emoji: bool = True,
                post_hour: int = 12, has_cta: bool = True) -> dict:
        """
        Predict engagement score (0-100).

        Parameters
        ----------
        platform     : instagram / linkedin / twitter / facebook / tiktok
        content_type : image / video / text / carousel / reel
        word_count   : caption word count (default 150)
        has_hashtag  : caption contains hashtags
        has_emoji    : caption contains emojis
        post_hour    : hour of day to post (0-23)
        has_cta      : caption contains a call-to-action

        Returns
        -------
        dict with engagement_score, tier, and source
        """
        if not self._try_load():
            result = _rule_based_predict(platform, content_type, word_count,
                                         has_hashtag, has_emoji, post_hour, has_cta)
        else:
            import numpy as np
            platform_enc = float(PLATFORMS.index(platform) if platform in PLATFORMS else 0)
            ctype_enc    = float(CONTENT_TYPES.index(content_type) if content_type in CONTENT_TYPES else 0)
            X = np.array([[platform_enc, ctype_enc, float(word_count),
                           float(has_hashtag), float(has_emoji),
                           float(post_hour > 0 and post_hour < 24),  # has_question proxy
                           float(post_hour), float(has_cta)]], dtype=np.float32)
            score = float(np.asarray(self._session.run(None, {"float_input": X})[0]).ravel()[0])
            score = max(0.0, min(100.0, score))
            result = {"engagement_score": round(score, 1), "source": "ml_onnx"}

        score = result["engagement_score"]
        result["tier"] = ("viral" if score >= 70 else "high" if score >= 50
                          else "average" if score >= 30 else "low")
        result["platform"] = platform
        result["content_type"] = content_type
        return result
