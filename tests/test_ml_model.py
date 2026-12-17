"""Regression test: ONNX regressors return a (1, 1) array; predict() must handle it."""
import pytest

from contentflow.ml_model import EngagementModelLoader

np = pytest.importorskip("numpy")


class _FakeSession:
    def run(self, _outputs, _inputs):
        return [np.array([[64.8]], dtype=np.float32)]


def test_predict_handles_2d_onnx_output():
    loader = EngagementModelLoader()
    loader._session = _FakeSession()
    loader._loaded = True
    result = loader.predict(platform="instagram", content_type="video", post_hour=18)
    assert result["source"] == "ml_onnx"
    assert result["engagement_score"] == 64.8
    assert result["tier"] == "high"


def test_predict_falls_back_to_rules_without_model():
    loader = EngagementModelLoader()
    loader._loaded = True  # pretend loading already failed
    result = loader.predict(platform="instagram", content_type="reel")
    assert result["source"] == "rule_based"
    assert 0 <= result["engagement_score"] <= 100
