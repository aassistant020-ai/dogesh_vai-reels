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

def test_prompt_lock_and_duration():
    from story_scripts import scene_prompt, planned_total_seconds, hook_text
    for s in STORIES:
        assert 58 <= planned_total_seconds(s) <= 60, (s["title"], planned_total_seconds(s))
        assert hook_text(s)
        for i, sc in enumerate(s["scenes"]):
            p = scene_prompt(sc, i)
            assert "NOT human" in p or "no humans" in p
            assert "no watermark" in p and "chai dukaan" in p
    dogesh_prompt = scene_prompt(STORIES[0]["scenes"][3], 3)
    assert "white suit" in dogesh_prompt and "gold chain" in dogesh_prompt

def test_thumbnail(tmp_path=None):
    import tempfile
    from make_thumbnail import make_thumbnail, hook_words, TW, TH
    from PIL import Image
    for s in STORIES:
        assert 1 <= len(hook_words(s).split()) <= 4
    out = os.path.join(tempfile.mkdtemp(), "thumb.jpg")
    make_thumbnail(STORIES[0], None, out)  # fallback bg, no image
    im = Image.open(out)
    assert im.size == (TW, TH) == (1280, 720) and os.path.getsize(out) > 5000

def test_pick_fallback_image():
    from make_story_video import pick_fallback_image
    assert pick_fallback_image(3, [0, 1, 2, 4, 5]) == 2   # tie: previous wins
    assert pick_fallback_image(3, [0, 5]) == 5             # nearest is next
    assert pick_fallback_image(0, [2, 3]) == 2             # first scene failed
    assert pick_fallback_image(7, [0, 6]) == 6             # last scene failed
    assert pick_fallback_image(3, {1: "a.jpg", 6: "b.jpg"}) == 1  # dict keys ok
    assert pick_fallback_image(3, []) is None              # zero real -> abort
    assert pick_fallback_image(3, [3]) is None             # only itself

def test_prepare_scene_frame_no_caption():
    import tempfile
    import make_story_video as msv
    from PIL import Image
    assert not hasattr(msv, "add_caption")  # burned caption/hook removed
    assert hasattr(msv, "moral_card")       # moral card stays
    d = tempfile.mkdtemp()
    src, dst = os.path.join(d, "src.jpg"), os.path.join(d, "frame.jpg")
    Image.new("RGB", (720, 1280), (30, 160, 90)).save(src, quality=95)
    msv.prepare_scene_frame(src, dst)
    im = Image.open(dst).convert("RGB")
    assert im.size == (msv.W, msv.H)
    # caption box / hook banner area-teo solid colour-i thakbe (kono text box na)
    for xy in [(360, 180), (360, 1000), (100, 1100), (620, 1100)]:
        px = im.getpixel(xy)
        assert all(abs(px[i] - (30, 160, 90)[i]) <= 12 for i in range(3)), (xy, px)

def test_tts_retries_then_aborts():
    import tempfile
    import make_story_video as msv
    calls = {"n": 0}
    async def flaky(text, speaker, out):
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("edge-tts down")
        with open(out, "wb") as fh:
            fh.write(b"fake-mp3")
    orig = msv.tts_one
    msv.tts_one = flaky
    try:
        out = os.path.join(tempfile.mkdtemp(), "s.mp3")
        msv.synthesize_tts("test", "dogesh", out, sleep_fn=lambda s: None)
        assert calls["n"] == 3 and os.path.getsize(out) > 0
        async def always_fail(text, speaker, out):
            calls["n"] += 1
            raise RuntimeError("edge-tts down")
        msv.tts_one = always_fail
        calls["n"] = 0
        try:
            msv.synthesize_tts("test", "dogesh", out, sleep_fn=lambda s: None)
            raise AssertionError("TTS fail hole abort howa uchit chilo")
        except RuntimeError as e:
            assert "abort" in str(e)
        assert calls["n"] == 3
    finally:
        msv.tts_one = orig

def test_fetch_image_six_attempts_and_api_key_header():
    import tempfile, urllib.parse
    import requests
    import make_story_video as msv
    seen = []
    class Resp:
        status_code = 429
        content = b""
    def fake_get(url, headers=None, timeout=None):
        seen.append((url, headers))
        return Resp()
    orig_get, orig_sleep = requests.get, msv.time.sleep
    orig_key = os.environ.get("POLLINATIONS_API_KEY")
    requests.get = fake_get
    msv.time.sleep = lambda s: None
    os.environ["POLLINATIONS_API_KEY"] = "test-key"
    try:
        out = os.path.join(tempfile.mkdtemp(), "scene.jpg")
        try:
            msv.fetch_image(out, STORIES[0]["scenes"][0], 0, STORIES[0]["title"])
            raise AssertionError("sob attempt fail hole RuntimeError uchit")
        except RuntimeError:
            pass
        assert not os.path.exists(out)  # placeholder/invalid file lekha hoy ni
    finally:
        requests.get, msv.time.sleep = orig_get, orig_sleep
        if orig_key is None:
            os.environ.pop("POLLINATIONS_API_KEY", None)
        else:
            os.environ["POLLINATIONS_API_KEY"] = orig_key
    assert len(seen) == 6
    assert all(h == {"Authorization": "Bearer test-key"} for _, h in seen)
    qs = [urllib.parse.parse_qs(urllib.parse.urlparse(u).query) for u, _ in seen]
    assert [q["model"][0] for q in qs] == ["flux", "flux", "turbo", "flux", "turbo", "turbo"]
    seeds = [q["seed"][0] for q in qs]
    assert seeds[0] == seeds[1] and len(set(seeds[2:])) == 4  # later seeds vary
    prompts = [urllib.parse.unquote(urllib.parse.urlparse(u).path) for u, _ in seen]
    assert len(prompts[-1]) < len(prompts[0])  # last attempt shorter prompt

def test_thumbnail_403_writes_status_with_alternative():
    import json, tempfile
    import upload_youtube as uy
    class Resp:
        def __init__(self, code):
            self.status_code = code
    class Session:
        def __init__(self, code):
            self.code = code
        def post(self, *a, **kw):
            return Resp(self.code)
    d = tempfile.mkdtemp()
    thumb = os.path.join(d, "thumbnail.jpg")
    with open(thumb, "wb") as fh:
        fh.write(b"jpeg-bytes")
    status = os.path.join(d, "thumbnail_status.json")
    result = uy.set_thumbnail(Session(403), "tok", "vid123", thumb, status_path=status)
    assert result["ok"] is False and result["http_status"] == 403
    assert "force-ssl" in result["alternative"] and "Studio" in result["alternative"]
    assert json.load(open(status)) == result
    ok = uy.set_thumbnail(Session(200), "tok", "vid123", thumb, status_path=status)
    assert ok["ok"] is True and ok["status"] == "set"

def test_youtube_token_scope_includes_force_ssl():
    from get_youtube_token import SCOPE
    assert "youtube.upload" in SCOPE and "youtube.force-ssl" in SCOPE
