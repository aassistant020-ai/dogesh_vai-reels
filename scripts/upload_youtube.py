"""Upload dogesh_reel.mp4 to YouTube as a Short (YouTube Data API v3).

OAuth refresh-token flow, resumable upload. Secrets come only from env
(GitHub Actions secrets) and are never printed.

Required env:
  YT_CLIENT_ID       Google OAuth client ID (secret)
  YT_CLIENT_SECRET   Google OAuth client secret (secret)
  YT_REFRESH_TOKEN   OAuth refresh token for the channel account (secret)
Optional env:
  YT_VIDEO_PATH      MP4 path (default: dogesh_reel.mp4)
  YT_PRIVACY         public | unlisted | private (default: public)
                     NOTE: unverified Google API projects may be forced to
                     private by YouTube until the project passes API audit.
  DOGESH_DATE        YYYY-MM-DD override for title theme/message (testing)
"""
import datetime
import json
import os
import sys

import requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = ("https://www.googleapis.com/upload/youtube/v3/videos"
              "?uploadType=resumable&part=snippet,status")

# Daily script system (video_scripts.py) — render-er sathe same script,
# tai video-te ja dekhay title/caption-eo tai. Import fail hole fallback.
try:
    from story_scripts import youtube_metadata as _script_metadata
except Exception:
    try:
        from video_scripts import youtube_metadata as _script_metadata
    except Exception:
        _script_metadata = None

THEME_NAMES = ["Sky Blue", "Sunset", "Mint", "Grape", "Sunny", "Rose", "Night"]
MESSAGES = [
    "Good Morning Bondhura!",
    "Ajker Din Ta Darun Hok!",
    "Hashi Khushi Thako!",
    "Dogesh Bhai Is Back!",
    "Nacho Gao Moja Koro!",
    "Positive Thako, Egiye Jao!",
    "Shubho Sokal Sobai Ke!",
]


def _fail(message):
    print(f"❌ {message}")
    sys.exit(1)


def daily_metadata(today=None):
    if today is None:
        date_str = os.environ.get("DOGESH_DATE", "")
        try:
            today = (datetime.date.fromisoformat(date_str) if date_str
                     else datetime.date.today())
        except ValueError:
            today = datetime.date.today()
    if _script_metadata is not None:
        return _script_metadata(today)
    idx = today.toordinal() % len(THEME_NAMES)
    theme, message = THEME_NAMES[idx], MESSAGES[idx]
    date_label = today.strftime("%d %b %Y")
    title = f"Dogesh Bhai Dance 🐶 {message} | {date_label} #Shorts"
    description = (
        f"{message}\n"
        f"Dogesh Bhai-r ajker daily dance reel — {theme} theme, {date_label}.\n"
        "Protidin notun theme, notun moja! Subscribe kore pashe thako. 🐶🔥\n\n"
        "#Shorts #DogeshBhai #3DCartoon #Dance #DesiHumour #DailyReel"
    )
    tags = ["Shorts", "Dogesh Bhai", "3D cartoon", "dance", "desi humour",
            "daily reel", theme]
    return title[:100], description, tags


def get_access_token(session, client_id, client_secret, refresh_token):
    try:
        resp = session.post(TOKEN_URL, data={
            "client_id": client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }, timeout=60)
    except requests.RequestException as exc:
        _fail(f"Google OAuth-e jogajog kora jayni: {exc.__class__.__name__}")
    if resp.status_code >= 400:
        # Body-te secret thakte pare, tai sudhu status + error code
        try:
            code = resp.json().get("error", "")
        except ValueError:
            code = ""
        _fail(f"OAuth token refresh fail ({resp.status_code} {code}). "
              "YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN check koro, "
              "refresh token expire/revoke hole notun kore banao.")
    token = resp.json().get("access_token")
    if not token:
        _fail("OAuth access token pawa jayni.")
    return token


def upload(session, access_token, video_path, title, description, tags, privacy):
    size = os.path.getsize(video_path)
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "24",  # Entertainment
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    try:
        init = session.post(UPLOAD_URL, json=body, headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(size),
            "X-Upload-Content-Type": "video/mp4",
        }, timeout=60)
    except requests.RequestException as exc:
        _fail(f"YouTube upload start kora jayni: {exc.__class__.__name__}")
    if init.status_code >= 400:
        _fail(f"YouTube upload session fail ({init.status_code}): "
              f"{init.text[:300]}")
    session_url = init.headers.get("Location")
    if not session_url:
        _fail("YouTube resumable upload URL dey ni.")

    with open(video_path, "rb") as fh:
        data = fh.read()
    try:
        put = session.put(session_url, data=data, headers={
            "Content-Type": "video/mp4",
            "Content-Length": str(size),
        }, timeout=600)
    except requests.RequestException as exc:
        _fail(f"YouTube-e video pathano jayni: {exc.__class__.__name__}")
    if put.status_code >= 400:
        _fail(f"YouTube upload fail ({put.status_code}): {put.text[:300]}")
    try:
        video_id = put.json().get("id")
    except ValueError:
        video_id = None
    if not video_id:
        _fail("Upload holo kintu video ID pawa jayni.")
    return video_id


THUMBNAIL_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"

THUMBNAIL_FIX_HINT = (
    "thumbnail.jpg GitHub Actions artifact-e ache — YouTube Studio theke "
    "manually bosano jabe (Studio > Content > video > Thumbnail). "
    "Permanent fix: youtube.force-ssl scope diye notun refresh token banao "
    "(scripts/get_youtube_token.py ekhon upload+force-ssl scope-i chay), "
    "tarpor GitHub Secret YT_REFRESH_TOKEN update koro — sudhu "
    "youtube.upload scope-e thumbnails.set 403 dey.")

def _write_thumbnail_status(result, status_path=None):
    """thumbnail_status.json-e result lekho (artifact hishebe check kora jay).
    Lekha fail holeo video upload atkabe na."""
    path = status_path or os.environ.get(
        "YT_THUMBNAIL_STATUS_PATH", "thumbnail_status.json").strip() \
        or "thumbnail_status.json"
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2)
    except Exception as exc:
        print(f"⚠️ thumbnail_status.json lekha jayni ({exc.__class__.__name__})")
    return result

def set_thumbnail(session, access_token, video_id, thumb_path, status_path=None):
    """Best-effort: scope na thakle (403) clear alternative log kore,
    thumbnail_status.json lekhe, kintu video upload atkay na.
    Returns the status dict that was written."""
    base = {"video_id": video_id, "thumbnail_path": thumb_path,
            "ok": False, "http_status": None}
    if not (thumb_path and os.path.isfile(thumb_path) and os.path.getsize(thumb_path) > 0):
        print("ℹ️ thumbnail file nei, skip")
        return _write_thumbnail_status(
            {**base, "status": "skipped_no_file",
             "detail": "thumbnail file pawa jayni ba khali"}, status_path)
    try:
        with open(thumb_path, "rb") as fh:
            resp = session.post(THUMBNAIL_URL, params={"videoId": video_id},
                                data=fh.read(), headers={
                                    "Authorization": f"Bearer {access_token}",
                                    "Content-Type": "image/jpeg"}, timeout=120)
        if resp.status_code >= 400:
            scope_note = (" (403: refresh token-e thumbnail scope nei — "
                          "youtube.upload scope diye thumbnails.set hoy na)"
                          if resp.status_code == 403 else "")
            print(f"⚠️ thumbnail set hoyni ({resp.status_code}){scope_note} — "
                  f"video upload thik ache. Alternative: {THUMBNAIL_FIX_HINT}")
            return _write_thumbnail_status(
                {**base, "status": "failed", "http_status": resp.status_code,
                 "detail": f"thumbnails.set HTTP {resp.status_code}{scope_note}",
                 "alternative": THUMBNAIL_FIX_HINT}, status_path)
        print("🖼️ thumbnail set hoyeche")
        return _write_thumbnail_status(
            {**base, "ok": True, "status": "set",
             "http_status": resp.status_code,
             "detail": "thumbnail set hoyeche"}, status_path)
    except Exception as exc:
        print(f"⚠️ thumbnail set hoyni ({exc.__class__.__name__}), video thik ache. "
              f"Alternative: {THUMBNAIL_FIX_HINT}")
        return _write_thumbnail_status(
            {**base, "status": "error",
             "detail": f"thumbnail request fail: {exc.__class__.__name__}",
             "alternative": THUMBNAIL_FIX_HINT}, status_path)

def main(session=None):
    client_id = os.environ.get("YT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YT_REFRESH_TOKEN", "").strip()
    video_path = os.environ.get("YT_VIDEO_PATH", "dogesh_reel.mp4").strip()
    privacy = os.environ.get("YT_PRIVACY", "public").strip().lower()
    if privacy not in ("public", "unlisted", "private"):
        _fail("YT_PRIVACY hote hobe: public / unlisted / private")
    if not (client_id and client_secret and refresh_token):
        _fail("YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN secret "
              "set kora nei. GitHub repo Settings > Secrets and variables "
              "> Actions-e add koro (guide: YOUTUBE-SETUP-BENGLISH.md).")
    if not os.path.isfile(video_path) or os.path.getsize(video_path) == 0:
        _fail(f"Video file pawa jayni ba khali: {video_path}")

    title, description, tags = daily_metadata()
    try:  # pinned comment text file (Studio/API diye pin korte hobe)
        from viral_plan import entry_for_date, pinned_comment
        with open("pinned_comment.txt", "w", encoding="utf-8") as f:
            f.write(pinned_comment(entry_for_date()))
    except Exception:
        pass
    session = session or requests.Session()
    print(f"🎬 YouTube Short upload hocche: {title}")
    access_token = get_access_token(session, client_id, client_secret,
                                    refresh_token)
    video_id = upload(session, access_token, video_path, title, description,
                      tags, privacy)
    print(f"✅ YouTube-e upload hoyeche! https://youtube.com/shorts/{video_id}")
    set_thumbnail(session, access_token, video_id,
                  os.environ.get("YT_THUMBNAIL_PATH", "thumbnail.jpg").strip())
    print("ℹ️ Video jodi private dekhay, Google API project unverified bole "
          "YouTube private kore diyeche — API audit/verification lagbe.")


if __name__ == "__main__":
    main()
