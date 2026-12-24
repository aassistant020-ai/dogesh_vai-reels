import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from dogesh_machine import check_render_ready, episode_for


def test_daily_new_place_and_side_characters():
    a = episode_for(datetime.date(2026, 12, 25))
    b = episode_for(datetime.date(2026, 12, 26))
    assert a["place"] != b["place"]
    assert a["side_characters"] != b["side_characters"]


def test_same_dogesh_face_lock_every_day():
    for i in range(10):
        ep = episode_for(datetime.date(2026, 12, 25) + datetime.timedelta(days=i))
        assert "exact same face" in ep["dogesh_lock"]
        assert all("exact same face" in p for p in ep["scene_prompts"])


def test_one_speaker_per_scene():
    ep = episode_for(datetime.date(2026, 12, 25))
    assert all(s["speaker"] in ("dogesh", "side") for s in ep["scenes"])
    assert all("mouths closed" in p for p in ep["scene_prompts"])


def test_gate_fails_closed_without_provider_key():
    ok, _ = check_render_ready({})
    assert ok is False
    ok, _ = check_render_ready({"VIDEO_GEN_API_KEY": "x"})
    assert ok is True
