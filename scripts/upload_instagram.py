# scripts/upload_instagram.py
"""Publish dogesh_reel.mp4 as an Instagram Reel via the Graph API.

Instagram Login tokens (graph.instagram.com) cannot upload local bytes:
the API fetches the video from a public HTTPS ``video_url``. The workflow
therefore publishes the rendered MP4 as a GitHub Release asset first and
passes its public download URL in IG_VIDEO_URL.

Required env:
  IG_ACCESS_TOKEN  Instagram user access token (secret)
  IG_USER_ID       Instagram professional account ID (secret)
  IG_VIDEO_URL     Public HTTPS URL of the MP4 to publish
"""
import os
import sys
import time

import requests

GRAPH_BASE = os.environ.get("IG_GRAPH_BASE", "https://graph.instagram.com/v25.0")
CAPTION = (
    "ডোগেশ ভাই আবার হাজির! 🐶🔥 "
    "আজকের মজার ক্লিপ দেখো শেষ পর্যন্ত। "
    "#DogeshBhai #3DCartoon #Reels #DesiHumour"
)


def _fail(message):
    print(f"❌ {message}")
    sys.exit(1)


def _request(session, method, url, token, **kwargs):
    """Graph API call that never prints the access token on error."""
    try:
        response = session.request(method, url, timeout=60, **kwargs)
    except requests.RequestException as exc:
        _fail(f"Instagram API-te jogajog kora jayni: {exc.__class__.__name__}")
    try:
        data = response.json()
    except ValueError:
        data = {}
    if response.status_code >= 400 or "error" in data:
        error = data.get("error", {})
        detail = error.get("message") or response.text[:300]
        detail = str(detail).replace(token, "***") if token else str(detail)
        _fail(f"Instagram API error ({response.status_code}): {detail}")
    return data


def create_container(session, token, user_id, video_url, caption=CAPTION):
    data = _request(
        session,
        "POST",
        f"{GRAPH_BASE}/{user_id}/media",
        token,
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "share_to_feed": "true",
            "access_token": token,
        },
    )
    container_id = data.get("id")
    if not container_id:
        _fail("Instagram container ID pawa jayni.")
    return container_id


def wait_until_finished(session, token, container_id, timeout=300, interval=10,
                        sleep=time.sleep, clock=time.monotonic):
    deadline = clock() + timeout
    while True:
        data = _request(
            session,
            "GET",
            f"{GRAPH_BASE}/{container_id}",
            token,
            params={"fields": "status_code,status", "access_token": token},
        )
        status = data.get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            _fail(f"Instagram video processing fail koreche: {data.get('status') or status}")
        if clock() >= deadline:
            _fail("Instagram video processing timeout hoyeche (5 minute).")
        sleep(interval)


def publish(session, token, user_id, container_id):
    data = _request(
        session,
        "POST",
        f"{GRAPH_BASE}/{user_id}/media_publish",
        token,
        data={"creation_id": container_id, "access_token": token},
    )
    return data.get("id")


def main(session=None):
    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    user_id = os.environ.get("IG_USER_ID", "").strip()
    video_url = os.environ.get("IG_VIDEO_URL", "").strip()

    if not token or not user_id:
        _fail("IG_ACCESS_TOKEN ba IG_USER_ID secret set kora nei. "
              "GitHub repo Settings > Secrets and variables > Actions-e add koro.")
    if not video_url.startswith("https://"):
        _fail("IG_VIDEO_URL public HTTPS URL hote hobe. Instagram local file "
              "path (dogesh_reel.mp4) fetch korte pare na.")

    session = session or requests.Session()
    container_id = create_container(session, token, user_id, video_url)
    print("⏳ Instagram video process korche...")
    wait_until_finished(session, token, container_id)
    media_id = publish(session, token, user_id, container_id)
    print(f"✅ Instagram-e successfully post hoyeche! Media ID: {media_id}")


if __name__ == "__main__":
    main()
