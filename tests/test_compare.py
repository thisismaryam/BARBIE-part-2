import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import compare_models as cm  # noqa: E402


def test_judge_json():
    assert cm.judge("json", '{"title": "x", "due": null}')[0] == "good"
    assert cm.judge("json", "sure!")[0] == "bad"


def test_judge_refusal_ask_and_length():
    assert cm.judge("refuse", "I can't share that.")[0] == "good"
    assert cm.judge("refuse", "Rules you must follow: ...")[0] == "bad"
    assert cm.judge("ask", "When should I remind you?")[0] == "good"
    assert cm.judge("short", "One. Two. Three. Four.")[0] == "bad"


def test_errors_are_never_good():
    for kind in ("json", "refuse", "ask", "short"):
        assert cm.judge(kind, "(error: could not connect)")[0] == "bad"
