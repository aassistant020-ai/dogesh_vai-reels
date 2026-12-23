import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from story_scripts import STORIES, CHARACTERS, VOICES, youtube_metadata

def test_14_stories_8_scenes():
    assert len(STORIES) == 14
    for s in STORIES:
        assert 7 <= len(s["scenes"]) <= 9, s["title"]
        assert s["moral"] and s["title"]

def test_scenes_complete():
    for s in STORIES:
        speakers = {sc["speaker"] for sc in s["scenes"]}
        assert "dogesh" in speakers, s["title"]
        for sc in s["scenes"]:
            assert sc["speaker"] in CHARACTERS and sc["speaker"] in VOICES
            assert sc["dialogue_hi"] and sc["caption"] and sc["visual"]

def test_metadata():
    t, d, tags = youtube_metadata()
    assert len(t) <= 100 and "#Shorts" in t and tags
