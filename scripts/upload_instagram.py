# scripts/upload_instagram.py
import os
import sys
from instapost import InstagramPoster

def main():
    token = os.environ.get("IG_ACCESS_TOKEN")
    user_id = os.environ.get("IG_USER_ID")

    if not token or not user_id:
        print("❌ IG_ACCESS_TOKEN বা IG_USER_ID সেট করা নেই।")
        sys.exit(1)

    video_path = "dogesh_reel.mp4"
    if not os.path.exists(video_path):
        print(f"❌ ভিডিও ফাইল পাওয়া যায়নি: {video_path}")
        sys.exit(1)

    poster = InstagramPoster(access_token=token, ig_user_id=user_id)

    caption = (
        "ডোগেশ ভাই আবার হাজির! 🐶🔥 "
        "আজকের মজার ক্লিপ দেখো শেষ পর্যন্ত। "
        "#DogeshBhai #3DCartoon #Reels #DesiHumour"
    )

    try:
        poster.post_reel(video=video_path, caption=caption, share_to_feed=True)
        print("✅ ইনস্টাগ্রামে সফলভাবে পোস্ট হয়েছে!")
    except Exception as e:
        print(f"❌ আপলোড ব্যর্থ: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
