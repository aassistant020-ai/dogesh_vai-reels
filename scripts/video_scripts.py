# scripts/video_scripts.py — Dogesh Bhai daily video script system
"""14-ta rotating daily script: hook, scene line, caption, hashtag.

Render (render_dogesh.py) on-screen line ney, upload (upload_youtube.py)
title/description/tags ney — tai video-te ja dekhay, title-eo tai thake.
Date diye script ghore, protidin alada; 14 din por abar repeat.
Benglish/Hindi-English mix, family friendly, Indian audience-er jonno.

Env: DOGESH_DATE=YYYY-MM-DD dile oi date-er script (test-er jonno).
"""
import datetime
import os

# Prottek script: hook (title), lines (intro/dance/closeup/finale on-screen),
# caption (description-er prothom ongsho), hashtags, tags, mood.
SCRIPTS = [
    {
        "hook": "Subah Ho Gayi, Dance Shuru!",
        "lines": {"intro": "Good Morning Bondhura!", "dance": "Nacho Nacho!",
                  "closeup": "Haso Aur Hasao!", "finale": "Din Darun Hok!"},
        "caption": "Subah subah Dogesh Bhai-r dance diye din shuru! ☀️🐶",
        "hashtags": ["#Shorts", "#DogeshBhai", "#GoodMorning", "#Dance", "#3DCartoon"],
        "tags": ["good morning", "dog dance", "3d cartoon", "shorts"],
        "mood": "morning energy",
    },
    {
        "hook": "Dogesh Bhai Ka Thumka!",
        "lines": {"intro": "Thumka Lagao!", "dance": "Left Right Left!",
                  "closeup": "Kya Style Hai!", "finale": "Full Masti!"},
        "caption": "Dogesh Bhai-r thumka dekhle hasi thambe na! 😂🐾",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Thumka", "#FunnyDog", "#Dance"],
        "tags": ["thumka", "funny dog", "dance", "desi humour"],
        "mood": "comedy dance",
    },
    {
        "hook": "Chai Garam, Mood Garam!",
        "lines": {"intro": "Chai Time!", "dance": "Garam Garam Nach!",
                  "closeup": "Ek Cup Aur?", "finale": "Mood Fresh!"},
        "caption": "Chai-er sathe Dogesh Bhai-r garam dance! ☕🔥",
        "hashtags": ["#Shorts", "#DogeshBhai", "#ChaiTime", "#DesiVibes", "#Dance"],
        "tags": ["chai", "desi vibes", "dog dance", "shorts"],
        "mood": "chai break",
    },
    {
        "hook": "Barish Mein Dance!",
        "lines": {"intro": "Barish Aa Gayi!", "dance": "Tip Tip Nacho!",
                  "closeup": "Bheege Bheege!", "finale": "Maza Aa Gaya!"},
        "caption": "Bristi manei Dogesh Bhai-r tip-tip dance! 🌧️🐶",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Barish", "#RainDance", "#3DCartoon"],
        "tags": ["rain dance", "barish", "3d cartoon", "shorts"],
        "mood": "rain fun",
    },
    {
        "hook": "Birthday Wala Dance!",
        "lines": {"intro": "Party Shuru!", "dance": "Cake Kahan Hai?",
                  "closeup": "Happy Birthday!", "finale": "Confetti Udao!"},
        "caption": "Karor birthday? Dogesh Bhai-r party dance pathiye dao! 🎂🎉",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Birthday", "#PartyDance", "#FunnyDog"],
        "tags": ["birthday dance", "party", "funny dog", "shorts"],
        "mood": "birthday party",
    },
    {
        "hook": "School Se Aaya Dogesh!",
        "lines": {"intro": "Padhai Khatam!", "dance": "Ab Khelne Chalo!",
                  "closeup": "Homework Done!", "finale": "Kal Phir Milenge!"},
        "caption": "Porashona sesh, ekhon Dogesh Bhai-r khela-dance! 🎒🐾",
        "hashtags": ["#Shorts", "#DogeshBhai", "#SchoolLife", "#KidsFun", "#Dance"],
        "tags": ["school", "kids fun", "dog dance", "shorts"],
        "mood": "after school",
    },
    {
        "hook": "Sunday Funday Dance!",
        "lines": {"intro": "Sunday Funday!", "dance": "No Tension Nacho!",
                  "closeup": "Relax Karo!", "finale": "Kal Monday Hai!"},
        "caption": "Robibar manei no tension, sudhu Dogesh dance! 😎🐶",
        "hashtags": ["#Shorts", "#DogeshBhai", "#SundayFunday", "#Weekend", "#Dance"],
        "tags": ["sunday", "weekend vibes", "dance", "shorts"],
        "mood": "weekend chill",
    },
    {
        "hook": "Dogesh Bhai Superstar!",
        "lines": {"intro": "Superstar Entry!", "dance": "Camera Idhar!",
                  "closeup": "Smile Please!", "finale": "Fan Club Zindabad!"},
        "caption": "Superstar Dogesh Bhai-r grand entry! ⭐🐶",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Superstar", "#3DCartoon", "#Dance"],
        "tags": ["superstar", "grand entry", "3d cartoon", "shorts"],
        "mood": "superstar entry",
    },
    {
        "hook": "Garmi Mein Thanda Dance!",
        "lines": {"intro": "Bahut Garmi Hai!", "dance": "Thanda Thanda Nach!",
                  "closeup": "Ice Cream Chahiye!", "finale": "Cool Cool!"},
        "caption": "Gorome Dogesh Bhai-r thanda-thanda dance! 🍦❄️",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Summer", "#IceCream", "#FunnyDog"],
        "tags": ["summer", "ice cream", "funny dog", "shorts"],
        "mood": "summer cool",
    },
    {
        "hook": "Dost Ke Saath Masti!",
        "lines": {"intro": "Dost Aa Gaya!", "dance": "Saath Mein Nacho!",
                  "closeup": "Best Friends!", "finale": "Dosti Zindabad!"},
        "caption": "Bondhu manei moja, Dogesh Bhai-r dosti dance! 🤝🐾",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Dosti", "#BestFriends", "#Dance"],
        "tags": ["friendship", "dosti", "dance", "shorts"],
        "mood": "friendship",
    },
    {
        "hook": "Mummy Ne Bulaya!",
        "lines": {"intro": "Mummy Bula Rahi!", "dance": "Jaldi Jaldi Nach!",
                  "closeup": "Khana Ready Hai!", "finale": "Pet Bhar Gaya!"},
        "caption": "Maa daklei Dogesh Bhai dour! Ghorer moja! 🏠😂",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Mummy", "#DesiHumour", "#FunnyDog"],
        "tags": ["desi humour", "mummy", "funny dog", "shorts"],
        "mood": "home comedy",
    },
    {
        "hook": "Cricket Jeet Gaye!",
        "lines": {"intro": "Match Jeet Gaye!", "dance": "Jeet Ka Dance!",
                  "closeup": "Champion Dogesh!", "finale": "Trophy Hamari!"},
        "caption": "Cricket jitle Dogesh Bhai-r jeet-er dance! 🏏🏆",
        "hashtags": ["#Shorts", "#DogeshBhai", "#Cricket", "#Jeet", "#Dance"],
        "tags": ["cricket", "champion", "dance", "shorts"],
        "mood": "cricket win",
    },
    {
        "hook": "Neend Nahi Aati!",
        "lines": {"intro": "Neend Nahi Aati!", "dance": "Raat Bhar Nacho!",
                  "closeup": "Aankhein Bhaari!", "finale": "Good Night!"},
        "caption": "Ghum na ele Dogesh Bhai-r raat-er dance! 🌙🐶",
        "hashtags": ["#Shorts", "#DogeshBhai", "#GoodNight", "#NightDance", "#3DCartoon"],
        "tags": ["good night", "night", "3d cartoon", "shorts"],
        "mood": "night owl",
    },
    {
        "hook": "Positive Raho, Aage Badho!",
        "lines": {"intro": "Positive Thako!", "dance": "Egiye Jao Nacho!",
                  "closeup": "Tum Kar Sakte Ho!", "finale": "Kal Aur Behtar!"},
        "caption": "Mon kharap? Dogesh Bhai bolche positive thako! 💪🐾",
        "hashtags": ["#Shorts", "#DogeshBhai", "#PositiveVibes", "#Motivation", "#Dance"],
        "tags": ["positive vibes", "motivation", "dance", "shorts"],
        "mood": "motivation",
    },
]


def _today():
    date_str = os.environ.get("DOGESH_DATE", "")
    try:
        return (datetime.date.fromisoformat(date_str) if date_str
                else datetime.date.today())
    except ValueError:
        return datetime.date.today()


def get_script(today=None):
    """Date onujayi ajker script (dict copy, sathe date_label)."""
    today = today or _today()
    script = dict(SCRIPTS[today.toordinal() % len(SCRIPTS)])
    script["date"] = today
    script["date_label"] = today.strftime("%d %b %Y")
    return script


def youtube_metadata(today=None):
    """(title, description, tags) — title 100 char-er modhye."""
    script = get_script(today)
    title = f"Dogesh Bhai 🐶 {script['hook']} | {script['date_label']} #Shorts"
    description = (
        f"{script['caption']}\n"
        f"Ajker script: {script['hook']} ({script['mood']}) — "
        f"{script['date_label']}.\n"
        "Protidin notun script, notun dance! Subscribe kore pashe thako. 🐶🔥\n\n"
        + " ".join(script["hashtags"])
    )
    tags = ["Shorts", "Dogesh Bhai", "3D cartoon", "daily reel"] + script["tags"]
    return title[:100], description, tags


if __name__ == "__main__":
    s = get_script()
    print(f"🎬 {s['date_label']}: {s['hook']} | lines={s['lines']}")
    print(youtube_metadata()[0])
