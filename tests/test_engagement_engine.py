import math
import pytest

from engagement_engine import EngagementEngine


def test_initial_state_defaults():
    engine = EngagementEngine("@gideon")
    assert engine.user_handle == "@gideon"
    assert engine.score == 0.0
    assert engine.verified is False


def test_initial_state_verified_user():
    engine = EngagementEngine("@verified_user", verified=True)
    assert engine.verified is True
    assert engine.score == 0.0


@pytest.mark.parametrize(
    "itype,count,expected_score",
    [
        ("like", 1, 1.0),
        ("comment", 1, 5.0),
        ("share", 1, 10.0),
        ("like", 3, 3.0),
        ("comment", 2, 10.0),
        ("share", 4, 40.0),
    ],
)
def test_process_interaction_non_verified_weights(itype, count, expected_score):
    engine = EngagementEngine("@user")
    result = engine.process_interaction(itype, count)
    assert result is True
    assert engine.score == expected_score


@pytest.mark.parametrize(
    "itype,count,expected_score",
    [
        ("like", 1, 1.5),
        ("comment", 1, 7.5),
        ("share", 1, 15.0),
        ("like", 2, 3.0),
        ("comment", 3, 22.5),
        ("share", 2, 30.0),
    ],
)
def test_process_interaction_verified_multiplier(itype, count, expected_score):
    engine = EngagementEngine("@verified", verified=True)
    result = engine.process_interaction(itype, count)
    assert result is True
    assert engine.score == expected_score


def test_process_interaction_accumulates_multiple_calls():
    engine = EngagementEngine("@user")
    assert engine.process_interaction("like", 2) is True
    assert engine.process_interaction("comment", 1) is True
    assert engine.process_interaction("share", 3) is True
    assert engine.score == 2 + 5 + 30



def test_process_interaction_invalid_type_returns_false_and_score_unchanged():
    engine = EngagementEngine("@user")
    engine.score = 12.0
    result = engine.process_interaction("bookmark", 5)
    assert result is False
    assert engine.score == 12.0



def test_process_interaction_negative_count_raises_value_error():
    engine = EngagementEngine("@user")
    with pytest.raises(ValueError, match="Negative count"):
        engine.process_interaction("like", -1)



def test_process_interaction_zero_count_is_allowed_and_keeps_score_same():
    engine = EngagementEngine("@user")
    result = engine.process_interaction("share", 0)
    assert result is True
    assert engine.score == 0.0


@pytest.mark.parametrize(
    "score,expected_tier",
    [
        (0, "Newbie"),
        (99.99, "Newbie"),
        (100, "Influencer"),
        (500, "Influencer"),
        (1000, "Influencer"),
        (1000.01, "Icon"),
    ],
)
def test_get_tier_boundaries(score, expected_tier):
    engine = EngagementEngine("@user")
    engine.score = score
    assert engine.get_tier() == expected_tier



def test_apply_penalty_reduces_score_without_unverifying_at_threshold():
    engine = EngagementEngine("@user", verified=True)
    engine.score = 100.0
    engine.apply_penalty(10)
    assert engine.verified is True
    assert engine.score == 0.0



def test_apply_penalty_unverifies_when_reports_exceed_ten():
    engine = EngagementEngine("@user", verified=True)
    engine.score = 200.0
    engine.apply_penalty(11)
    assert engine.verified is False
    assert engine.score == 0.0



def test_apply_penalty_partial_reduction():
    engine = EngagementEngine("@user")
    engine.score = 250.0
    engine.apply_penalty(1)
    assert math.isclose(engine.score, 200.0)



def test_apply_penalty_never_allows_negative_score():
    engine = EngagementEngine("@user")
    engine.score = 50.0
    engine.apply_penalty(15)
    assert engine.score == 0.0



def test_apply_penalty_zero_reports_keeps_score_same():
    engine = EngagementEngine("@user", verified=True)
    engine.score = 80.0
    engine.apply_penalty(0)
    assert engine.score == 80.0
    assert engine.verified is True



def test_verified_user_can_lose_verified_then_future_interactions_use_normal_weights():
    engine = EngagementEngine("@user", verified=True)
    engine.process_interaction("share", 2)  # 30 points while verified
    engine.apply_penalty(11)  # score goes to 0 and verified removed
    assert engine.verified is False
    engine.process_interaction("comment", 2)
    assert engine.score == 10.0
