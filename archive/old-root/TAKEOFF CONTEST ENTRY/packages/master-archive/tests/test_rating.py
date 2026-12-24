import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from models import Artifact
from rating import check_promotion_threshold, RatingEngine


def test_promotion_threshold():
    a = Artifact(id="x", artifact_type="formula", name="f", creator="bot")
    a.rating = 4.6
    a.usage_count = 150
    assert check_promotion_threshold(a) is True

    b = Artifact(id="y", artifact_type="formula", name="g", creator="bot")
    b.rating = 4.0
    b.usage_count = 150
    assert check_promotion_threshold(b) is False

    c = Artifact(id="z", artifact_type="formula", name="h", creator="bot")
    c.rating = 4.6
    c.usage_count = 50
    assert check_promotion_threshold(c) is False


def test_rating_engine_rate():
    a = Artifact(id="x", artifact_type="formula", name="f", creator="bot")
    a.performance = {"accuracy": 0.9}
    a.usage_count = 50
    a.rating = 0.8
    re = RatingEngine()
    score = re.rate(a)
    assert isinstance(score, float)
    assert 0 <= a.rating <= 5
