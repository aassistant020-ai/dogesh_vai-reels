# scripts/viral_plan.py — Dogesh viral growth system (Alex approved 2026-12-23)
"""30 diner calendar, hook niyom, title/thumbnail formula, pinned comment,
playlist template, posting time, analytics checklist.
Formula: Dogesh hero fixed (look + catchphrase), side character + jaiga
prottek din notun. Schedule ON na — sample pass hole tobei.
"""
import datetime

CATCHPHRASE = "Dogesh hai, to tension khatam!"
HERO_LOCK = ("Dogesh Bhai: brown dog, white suit, sunglasses, gold chain, "
             "red collar bell — look prottek video-te ek")
POSTING = {"shorts_ist": "19:30", "instagram_ist": "20:30",
           "best_days": ["Friday", "Saturday"],
           "note": "7:30 PM prime time suru; render age start korte hobe"}
PLAYLISTS = ["Dogesh Bhai — Roz Nayi Kahani", "Dogesh Part 1-2 Series"]
HASHTAGS = ["#DogeshBhai", "#HindiKahani", "#Shorts"]
HOOK_RULES = [
    "Majhkhan theke suru: sobcheye dramatic muhurto prothom 2 second-e",
    "Mukh close-up, frame-er 60%, boro emotion (kanna/rag/obak)",
    "Proshno ba challenge diye suru, uttor seshe",
    "Ulto drishyo: poshu manush-er peshay (doctor/police/teacher)",
    "Logo/intro/title card na — prothom frame-i golpo",
    "Sesh line loop + catchphrase: " + CATCHPHRASE,
]
THUMBNAIL_RULES = ["3-4 word boro text", "mukh frame-er ordhek",
                   "2 character-er emotion opposite",
                   "bright ek rong background, holud/sada text kalo outline",
                   "thumbnail proshno, title uttor-er ishara — ek kotha na"]
ANALYTICS_CHECKLIST = [
    ("Prothom 3s retention <60%", "Hook durbol", "Hook bodol, close-up age"),
    ("Avg view duration <70%", "Majhkhane boring", "Scene chhoto, proti 5s twist"),
    ("CTR <4% (long)", "Thumbnail/title durbol", "Mukh boro, text kom, proshno title"),
    ("Share beshi view kom", "Golpo bhalo packaging kharap", "Title/thumbnail A/B"),
    ("Comment-e Part 2 chawa", "Series kaj korche", "Oi character diye aro episode"),
    ("Ek video 5x view", "Winning formula", "7 dine eki type 3 sequel"),
    ("Robibar review", "Top 3 / bottom 3 + karon", "Porer saptah-er bodol thik"),
]

# (jaiga, notun character, hook/golpo, thumb_text)
CALENDAR_30 = [
 ("Salon","Goat barber, monkey kid, buffalo","Bachcha chul katte bhoy pay","CHUL KATTE BHOY!"),
 ("Hospital","Cat nurse, elephant patient","Boro hathi injection-e bhoy","INJECTION SE DARR!"),
 ("Train","Rabbit TT, fox bina ticket","Bina ticket-e dhora","BINA TICKET PAKDA!"),
 ("School","Owl teacher, donkey student","Porikkhay nakal","NAKAL PAKDI GAYI!"),
 ("Bazar","Parrot dokandar, crow chor","Ojon-e thokano","WAZAN MEIN CHORI!"),
 ("Dhaba","Pig cook, poor mouse","Garib-ke khabar na dewa","GARIB KO KHANA NAHI?"),
 ("Mela Part 1","Bear jadukar","Bachcha hariye jay (cliffhanger)","BACHCHA GAYAB!"),
 ("Mela Part 2","Bear jadukar","Dogesh khuje pay","DOGESH NE DHUNDHA!"),
 ("Bank","Turtle manager, cheetah","Tara-huro vs dhoiryo","JALDI YA SABR?"),
 ("Cricket math","Kangaroo batsman","Last ball-e 6 lagbe","LAST BALL 6!"),
 ("Post office","Pigeon postman","Bhul chithi, thik bhalobasha","GALAT CHITTHI!"),
 ("Garage","Rhino mechanic","Gari thik na kore taka","PAISA LE LIYA!"),
 ("Biye bari","Peacock bor, henna cat","Saj niye hasi","DULHA SHARMA GAYA!"),
 ("Police station","Buffalo havaldar, goat chor","Mithya mamla","JHOOTHA CASE!"),
 ("Cinema hall","Monkey ticket blacker","Black ticket-er porinoti","BLACK TICKET!"),
 ("Gym","Hippo trainer, thin rabbit","Body banano-r lobh","BODY BANEGI?"),
 ("Library","Owl librarian, mouse","Boi churi","KITAB CHORI!"),
 ("Airport","Eagle pilot, penguin","Urote bhoy pay pakhi","UDNE SE DARR!"),
 ("Farm","Cow malik, lazy donkey","Kaj na kore khawa","KAAM CHOR!"),
 ("Brishti gram Part 1","Frog boatman","Bonna asche","BAADH AA GAYI!"),
 ("Brishti gram Part 2","Frog boatman","Sobai-ke bachano","SABKO BACHAYA!"),
 ("Hotel","Fox waiter, rich lion","Ameer-er ohonkar","AMEER KA GHAMAND!"),
 ("Mobile dokan","Parrot salesman, old goat","Thokano phone","THAGA PHONE!"),
 ("Circus","Tiger ringmaster, small dog","Bhoy joy","DARR KHATAM!"),
 ("Rasta","Old turtle bhikkhuk","Dan-er fol","DAAN KA PHAL!"),
 ("Bus stand","Camel driver, cat maa","Maa-er jonno seat","MAA KE LIYE SEAT!"),
 ("Photo studio","Peacock model, crow","Sundor mane mon","SUNDAR KAUN?"),
 ("Ice-cream thela","Bear bikreta, bachchara","Bhag kore khawa","BAANT KE KHAYA!"),
 ("Court","Owl judge, fox ukil","Sotto joy","SACH JEETA!"),
 ("Dogesh-er jonmodin","Sob purono character","Sera muhurto, notun series","HAPPY BIRTHDAY DOGESH!"),
]

def calendar_entry(day_index):
    place, chars, hook, thumb = CALENDAR_30[day_index % 30]
    return {"day": day_index % 30 + 1, "place": place, "characters": chars,
            "hook": hook, "thumb_text": thumb,
            "part": 1 if "Part 1" in place else 2 if "Part 2" in place else None}

def entry_for_date(today=None):
    today = today or datetime.date.today()
    return calendar_entry(today.toordinal())

def viral_title(entry, emoji="😱"):
    part = f" Part {entry['part']}" if entry.get("part") else ""
    t = f"{entry['hook']} {emoji} Phir Dogesh Aaya!{part} | Dogesh Bhai Hindi Kahani #Shorts"
    return t[:100]

def viral_description(entry, moral=""):
    lines = [f"{entry['place']}-e {entry['hook']} — Dogesh Bhai ki nayi kahani!",
             f"Naye character: {entry['characters']}"]
    if moral:
        lines.append(f"Seekh: {moral}")
    lines += [f'"{CATCHPHRASE}"', "",
              "Roz nayi Hindi moral kahani ke liye subscribe karo! 🐶",
              "Playlist: " + " | ".join(PLAYLISTS), "",
              " ".join(HASHTAGS), "", "AI-generated animated story."]
    return "\n".join(lines)

def pinned_comment(entry):
    if entry.get("part") == 1:
        return "Part 2 chahiye? 👇 Comment mein batao, kal aayega!"
    return "Aap hote to kya karte? 👇 Comment mein batao!"

def community_poll(entry, next_entry):
    return (f"Kal Dogesh kothay jabe? 👇\n"
            f"1) {next_entry['place']}  2) Surprise jaiga")

def meta_for_date(today=None, moral=""):
    e = entry_for_date(today)
    return {"calendar": e, "title": viral_title(e),
            "description": viral_description(e, moral),
            "thumb_text": e["thumb_text"], "pinned_comment": pinned_comment(e),
            "playlists": PLAYLISTS, "posting": POSTING,
            "hook_rules": HOOK_RULES, "catchphrase": CATCHPHRASE}
