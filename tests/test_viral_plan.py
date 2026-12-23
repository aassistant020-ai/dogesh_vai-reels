import os, sys, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from viral_plan import (CALENDAR_30, CATCHPHRASE, HOOK_RULES, PLAYLISTS,
                        calendar_entry, meta_for_date, pinned_comment)

def test_calendar_30_notun_jaiga():
    assert len(CALENDAR_30) == 30
    places = [c[0] for c in CALENDAR_30]
    assert len(set(places)) >= 28  # Part1/2 chara sob notun jaiga
    for place, chars, hook, thumb in CALENDAR_30:
        assert chars and hook and 2 <= len(thumb.split()) <= 5

def test_part_series():
    assert calendar_entry(6)["part"] == 1
    assert calendar_entry(7)["part"] == 2
    assert "Part 2" in pinned_comment(calendar_entry(6))

def test_meta_formula():
    m = meta_for_date(datetime.date(2026, 12, 24), moral="madad karo")
    assert len(m["title"]) <= 100 and "#Shorts" in m["title"]
    assert CATCHPHRASE in m["description"]
    assert m["description"].count("#") == 3
    assert "AI-generated" in m["description"] and PLAYLISTS[0] in m["description"]
    assert m["pinned_comment"] and len(HOOK_RULES) == 6

def test_story_metadata_viral():
    from story_scripts import youtube_metadata
    t, d, tags = youtube_metadata(datetime.date(2026, 12, 24))
    assert len(t) <= 100 and "Phir Dogesh Aaya" in t
    assert CATCHPHRASE in d and d.count("#") == 3 and tags
