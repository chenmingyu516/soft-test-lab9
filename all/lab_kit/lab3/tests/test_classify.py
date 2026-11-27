"""实验 3：先用纸面算，再用本文件实测对账（本文件由你补充，可只保留骨架）"""
import pytest

from app.classify import classify_score


@pytest.mark.parametrize("score,expected", [(90, "A"), (89, "B"), (75, "B"), (74, "C"), (60, "C"), (59, "D")])
def test_boundaries(score, expected):
    assert classify_score(score) == expected


def test_retake_cap():
    assert classify_score(95, is_retake=True) == "B"


def test_appeal_upgrade():
    assert classify_score(50, has_appeal=True) == "C"


def test_invalid():
    with pytest.raises(ValueError):
        classify_score(101)
