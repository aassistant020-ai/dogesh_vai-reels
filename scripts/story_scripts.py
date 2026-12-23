# scripts/story_scripts.py — Dogesh Bhai moral story system (original)
"""14 rotating original Hindi moral stories, Indian village / chai dukaan.

Style (Alex example, adapted original — no copying): realistic AI animal
characters in human clothes, hero Dogesh Bhai (brown dog, white suit,
sunglasses, gold chain, red collar with bell), old turtle chaiwala,
rabbit kid, bull villain and village friends. ~45-60s vertical Shorts.
Each scene: speaker, Hindi dialogue (Devanagari for TTS), Roman caption,
visual description (image prompt is composed in make_story_video.py).
Env DOGESH_DATE=YYYY-MM-DD picks that date's story.
"""
import datetime
import os

CHARACTERS = {
    "dogesh": "anthropomorphic brown DOG character with a real dog head, floppy ears and snout, standing upright on two legs like a cartoon hero, NOT a human, no human face, wearing a clean white suit, black sunglasses on his dog face, thick gold chain, red collar with golden bell",
    "turtle": "anthropomorphic old TURTLE character with real turtle head and shell, NOT human, wearing cream kurta and brown Nehru jacket, round spectacles, kind smile, same character every scene",
    "rabbit": "anthropomorphic small white RABBIT kid with long ears, NOT human, wearing blue school shirt, grey shorts and red backpack, same character every scene",
    "bull": "anthropomorphic big black BULL villain with horns and bull head, NOT human, wearing dark maroon jacket, gold earring, angry expression, same character every scene",
    "goat": "anthropomorphic GOAT character with real animal head, NOT human, wearing a colourful Indian saree, same character every scene",
    "monkey": "anthropomorphic MONKEY character with real animal head, NOT human, wearing a yellow t-shirt and cap, same character every scene",
    "cat": "anthropomorphic CAT character with real animal head, NOT human, wearing a green salwar suit, same character every scene",
    "elephant": "anthropomorphic ELEPHANT character with real animal head, NOT human, wearing a pink kurta, same character every scene",
    "fox": "anthropomorphic FOX character with real animal head, NOT human, wearing a purple waistcoat, same character every scene",
    "hen": "anthropomorphic HEN character with real animal head, NOT human, wearing a simple cotton saree with her chicks, same character every scene",
    "narrator": "Indian village morning scene",
}
SPEAKER_NAMES = {"dogesh": "Dogesh Bhai", "turtle": "Kachua Dada", "rabbit": "Chotu Khargosh",
                 "bull": "Bhainsa Bhai", "goat": "Bakri Didi", "monkey": "Bandar Mama",
                 "cat": "Billi Didi", "elephant": "Hathi Bhai", "fox": "Lomdi Chacha",
                 "hen": "Murgi Maa", "narrator": "Kahani"}
# edge-tts Hindi voices per character (rate/pitch give character feel)
VOICES = {
    "dogesh": ("hi-IN-MadhurNeural", "-5%", "-10Hz"),
    "turtle": ("hi-IN-MadhurNeural", "-25%", "-25Hz"),
    "rabbit": ("hi-IN-SwaraNeural", "+10%", "+40Hz"),
    "bull": ("hi-IN-MadhurNeural", "-10%", "-40Hz"),
    "goat": ("hi-IN-SwaraNeural", "-5%", "+0Hz"),
    "monkey": ("hi-IN-MadhurNeural", "+15%", "+30Hz"),
    "cat": ("hi-IN-SwaraNeural", "+5%", "+15Hz"),
    "elephant": ("hi-IN-MadhurNeural", "-15%", "-20Hz"),
    "fox": ("hi-IN-MadhurNeural", "+0%", "+10Hz"),
    "hen": ("hi-IN-SwaraNeural", "-10%", "-5Hz"),
    "narrator": ("hi-IN-SwaraNeural", "-5%", "+0Hz"),
}
SETTING = ("Indian village chai dukaan, clay tea stall with kettle and glasses, "
           "banyan tree, mud houses, morning golden light, photorealistic anthropomorphic animal "
           "characters with animal heads wearing human clothes, no humans, no people, cinematic vertical composition, ultra detailed, no text, no watermark, no logo")


STYLE_LOCK = ("photorealistic 3D animated film still, realistic anthropomorphic animal characters "
  "with animal heads and paws wearing human clothes, standing upright, expressive faces, "
  "warm Indian village colours, golden hour light, shallow depth of field, vertical 9:16 composition, "
  "main character large in frame, centre composition, ultra detailed fur, no humans, no people, "
  "no human face, no text, no letters, no watermark, no logo, no extra limbs")
CAMERA_SHOTS = ["close-up hero shot, low angle", "medium two-shot at eye level",
  "over-the-shoulder shot", "wide establishing shot of the chai dukaan",
  "close-up emotional face shot", "side tracking shot", "low angle dramatic shot",
  "warm group shot, everyone smiling at camera"]

def scene_prompt(scene, idx=0):
    """Locked prompt: same character description + style every scene."""
    return (f"{CHARACTERS[scene['speaker']]}, {scene['visual']}, {SETTING}, "
            f"{CAMERA_SHOTS[idx % len(CAMERA_SHOTS)]}, {STYLE_LOCK}")

def hook_text(story):
    return story["scenes"][0]["caption"]

def estimate_scene_seconds(scene):
    # Hindi TTS ~13 chars/sec at chosen rates; min 4.5s keeps pacing cinematic
    return max(6.9, len(scene["dialogue_hi"]) / 11.0 + 1.2)

def planned_total_seconds(story, moral_card=4.0):
    return sum(estimate_scene_seconds(sc) for sc in story["scenes"]) + moral_card

def S(speaker, hi, caption, visual):
    return {"speaker": speaker, "dialogue_hi": hi, "caption": caption, "visual": visual}

STORIES = [
 {"title": "Chai Dukaan Ka Sach", "moral": "Sach bolne wala hi asli hero hota hai.",
  "scenes": [
   S("narrator","गाँव की सुबह थी, कछुआ दादा की चाय की दुकान पर भीड़ थी।","Gaon ki subah, chai dukaan par bheed thi.","village chai stall morning crowd of animals"),
   S("rabbit","दादा, मेरी गुल्लक के पैसे खो गए!","Dada, meri gullak ke paise kho gaye!","rabbit kid crying at chai stall, empty piggy bank"),
   S("bull","हा हा! छोटे बच्चे पैसे नहीं संभाल सकते!","Ha ha! Chhote bachche paise nahi sambhal sakte!","bull villain laughing at rabbit kid"),
   S("dogesh","रुको! डॉगेश भाई के होते कोई नहीं रोएगा।","Ruko! Dogesh Bhai ke hote koi nahi royega.","hero dog in white suit arriving heroically at chai stall"),
   S("dogesh","चोटू, आखिरी बार गुल्लक कहाँ रखी थी?","Chotu, aakhri baar gullak kahan rakhi thi?","hero dog kneeling kindly asking rabbit kid"),
   S("rabbit","पेड़ के नीचे... अरे! वहाँ तो मेरी गुल्लक है!","Ped ke neeche... are! Wahan to meri gullak hai!","rabbit kid finding piggy bank under banyan tree, happy"),
   S("turtle","देखा बेटा, घबराने से नहीं, सोचने से हल मिलता है।","Dekha beta, ghabrane se nahi, sochne se hal milta hai.","old turtle giving chai to everyone, smiling"),
   S("dogesh","याद रखो दोस्तों, सच और सब्र ही असली ताकत है!","Yaad rakho, sach aur sabr hi asli taakat hai!","hero dog with friends drinking chai together sunset")]},
 {"title": "Muft Ki Chai", "moral": "Mehnat ki kamai ka swad sabse meetha hota hai.",
  "scenes": [
   S("bull","कछुआ दादा, आज चाय मुफ्त में दो!","Kachua Dada, aaj chai muft mein do!","bull demanding free chai at stall"),
   S("turtle","बेटा, मेरी दुकान छोटी है, मुफ्त कैसे दूँ?","Beta, meri dukaan chhoti hai, muft kaise dun?","old turtle worried at chai stall"),
   S("dogesh","भैंसा भाई, ताकत दिखानी है तो काम में दिखाओ।","Bhainsa Bhai, taakat dikhani hai to kaam mein dikhao.","hero dog stopping bull calmly"),
   S("dogesh","दादा की दुकान की लकड़ी काट दो, चाय मेरी तरफ से!","Dada ki dukaan ki lakdi kaat do, chai meri taraf se!","hero dog pointing at pile of firewood"),
   S("bull","ठीक है... ये काम तो मैं मिनटों में कर दूँगा!","Thik hai... ye kaam to main minton mein kar dunga!","bull chopping firewood with axe"),
   S("rabbit","वाह! भैंसा भाई तो सच में बहुत ताकतवर हैं!","Wah! Bhainsa Bhai to sach mein taakatvar hain!","rabbit kid clapping, wood pile ready"),
   S("turtle","लो बेटा, तुम्हारी मेहनत की चाय सबसे मीठी है।","Lo beta, tumhari mehnat ki chai sabse meethi hai.","turtle serving chai to bull"),
   S("dogesh","मेहनत से कमाया हुआ हर घूँट मीठा होता है!","Mehnat se kamaya har ghoont meetha hota hai!","all friends drinking chai happily")]},
 {"title": "Chotu Ka Homework", "moral": "Padhai se bhaagna nahi, samajhna chahiye.",
  "scenes": [
   S("rabbit","मुझे पढ़ाई बिल्कुल पसंद नहीं! खेलना है!","Mujhe padhai pasand nahi! Khelna hai!","rabbit kid throwing school bag, village path"),
   S("monkey","हा हा! पढ़ाई छोड़ो, मेरे साथ केले खाओ!","Ha ha! Padhai chhodo, mere saath kele khao!","monkey offering bananas"),
   S("dogesh","चोटू, बिना पढ़े दुकान का हिसाब कैसे करोगे?","Chotu, bina padhe dukaan ka hisaab kaise karoge?","hero dog at chai stall with notebook"),
   S("turtle","बेटा, एक कप चाय के दस रुपये, तीन कप के कितने?","Beta, ek cup chai 10 rupaye, teen cup ke kitne?","turtle asking rabbit a maths question"),
   S("rabbit","उम्म... मुझे नहीं पता...","Umm... mujhe nahi pata...","rabbit kid confused scratching head"),
   S("dogesh","देखा? पढ़ाई हर जगह काम आती है। आओ, मैं सिखाता हूँ।","Dekha? Padhai har jagah kaam aati hai. Aao, main sikhata hun.","hero dog teaching rabbit under banyan tree"),
   S("rabbit","तीस रुपये! मैंने कर लिया! पढ़ाई तो मज़ेदार है!","Tees rupaye! Maine kar liya! Padhai to mazedar hai!","rabbit kid celebrating with notebook"),
   S("dogesh","ज्ञान ही सबसे बड़ी दौलत है, दोस्तों!","Gyaan hi sabse badi daulat hai, doston!","hero and rabbit high five, school bell")]},
 {"title": "Barish Mein Madad", "moral": "Mushkil mein madad karna hi insaaniyat hai.",
  "scenes": [
   S("narrator","अचानक तेज़ बारिश आई, पूरा गाँव भीग गया।","Achanak tez barish aayi, pura gaon bheeg gaya.","heavy rain Indian village animals running"),
   S("hen","मेरे बच्चे! मेरा घोंसला पानी में बह गया!","Mere bachche! Mera ghonsla paani mein beh gaya!","hen with chicks in rain, nest flooded"),
   S("dogesh","मुर्गी माँ, घबराओ मत! डॉगेश भाई आ गया!","Murgi Maa, ghabrao mat! Dogesh Bhai aa gaya!","hero dog running in rain with umbrella"),
   S("elephant","मैं अपनी सूँड़ से पानी हटा देता हूँ!","Main apni soond se paani hata deta hun!","baby elephant spraying water away"),
   S("bull","मैं भी मदद करूँगा, लकड़ी का घर बनाता हूँ!","Main bhi madad karunga, lakdi ka ghar banata hun!","bull carrying wooden planks in rain"),
   S("rabbit","मैं सूखी घास लाया हूँ बच्चों के लिए!","Main sookhi ghaas laya hun bachchon ke liye!","rabbit carrying dry grass"),
   S("hen","धन्यवाद दोस्तों, तुम सब मेरे परिवार हो।","Dhanyavaad doston, tum sab mera parivaar ho.","hen and chicks safe in new nest"),
   S("dogesh","मिलकर काम करो, तो बारिश भी हार जाती है!","Milkar kaam karo, to barish bhi haar jati hai!","all animals together after rain, rainbow")]},
 {"title": "Jhootha Lomdi Chacha", "moral": "Jhooth ke paon nahi hote.",
  "scenes": [
   S("fox","सुनो सुनो! शहर में सोने की बारिश हो रही है!","Suno suno! Shahar mein sone ki barish ho rahi hai!","fox announcing in village square"),
   S("monkey","सोने की बारिश? मैं अभी भागता हूँ!","Sone ki barish? Main abhi bhagta hun!","monkey running excited"),
   S("dogesh","रुको! पहले सच जानो, फिर कदम बढ़ाओ।","Ruko! Pehle sach jano, phir kadam badhao.","hero dog stopping crowd"),
   S("cat","लोमड़ी चाचा, ये खबर कहाँ से मिली?","Lomdi Chacha, ye khabar kahan se mili?","cat questioning fox"),
   S("fox","वो... वो... मैंने तो बस मज़ाक किया था...","Wo... wo... maine to bas mazak kiya tha...","fox embarrassed, ears down"),
   S("turtle","बेटा, झूठी खबर से लोग परेशान होते हैं।","Beta, jhoothi khabar se log pareshan hote hain.","turtle advising fox at chai stall"),
   S("fox","माफ़ करना दोस्तों, अब कभी झूठ नहीं बोलूँगा।","Maaf karna doston, ab kabhi jhooth nahi bolunga.","fox apologising to village"),
   S("dogesh","सच बोलो, सबका भरोसा जीतो!","Sach bolo, sabka bharosa jeeto!","hero dog and friends smiling")]},
 {"title": "Ek Cup Chai, Sau Dost", "moral": "Baantne se khushi badhti hai.",
  "scenes": [
   S("rabbit","आज मेरे पास सिर्फ़ एक कप चाय के पैसे हैं।","Aaj mere paas sirf ek cup chai ke paise hain.","rabbit kid with one coin at stall"),
   S("goat","मेरे पास भी कुछ नहीं है बेटा...","Mere paas bhi kuch nahi hai beta...","goat lady sad at chai stall"),
   S("dogesh","तो क्या हुआ? एक कप हम सब बाँटकर पिएँगे!","To kya hua? Ek cup hum sab baantkar piyenge!","hero dog ordering one big chai pot"),
   S("turtle","डॉगेश भाई, आज चाय मेरी तरफ से सबको!","Dogesh Bhai, aaj chai meri taraf se sabko!","turtle serving chai to all"),
   S("monkey","वाह! बाँटने वाली चाय का स्वाद ही अलग है!","Wah! Baantne wali chai ka swad hi alag hai!","monkey drinking chai happily"),
   S("bull","मुझे भी... एक घूँट मिलेगा?","Mujhe bhi... ek ghoont milega?","bull shyly asking"),
   S("dogesh","आओ भैंसा भाई, दोस्ती में सब बराबर!","Aao Bhainsa Bhai, dosti mein sab barabar!","hero welcoming bull to group"),
   S("narrator","बाँटने से खुशी घटती नहीं, बढ़ती है।","Baantne se khushi ghatti nahi, badhti hai.","village friends chai party sunset")]},
 {"title": "Ghamand Ka Sir Neecha", "moral": "Ghamand hamesha girata hai.",
  "scenes": [
   S("bull","मैं इस गाँव का सबसे ताकतवर हूँ! कोई मुझसे बड़ा नहीं!","Main gaon ka sabse taakatvar hun!","bull flexing muscles in village"),
   S("dogesh","ताकत अच्छी है भाई, पर घमंड बुरा है।","Taakat achhi hai bhai, par ghamand bura hai.","hero dog calmly advising bull"),
   S("bull","देखो, ये भारी पत्थर मैं अकेले उठाऊँगा!","Dekho, ye bhari patthar main akele uthaunga!","bull trying to lift huge rock"),
   S("narrator","पत्थर हिला भी नहीं, भैंसा भाई गिर पड़े।","Patthar hila bhi nahi, Bhainsa Bhai gir pade.","bull fallen beside rock, dust"),
   S("elephant","आओ, हम सब मिलकर उठाते हैं!","Aao, hum sab milkar uthate hain!","elephant and animals pushing rock together"),
   S("rabbit","हो गया! मिलकर तो पहाड़ भी हिल जाता है!","Ho gaya! Milkar to pahad bhi hil jata hai!","rock moved, animals celebrating"),
   S("bull","माफ़ करना... घमंड ने मुझे गिरा दिया।","Maaf karna... ghamand ne mujhe gira diya.","bull apologising head down"),
   S("dogesh","ताकत विनम्रता के साथ ही शोभा देती है!","Taakat vinamrata ke saath hi shobha deti hai!","hero patting bull shoulder, friends")]},
 {"title": "Khoya Hua Bachcha", "moral": "Himmat aur samajh se har mushkil hal hoti hai.",
  "scenes": [
   S("goat","मेरा बच्चा मेले में खो गया! कोई मदद करो!","Mera bachcha mele mein kho gaya! Koi madad karo!","goat lady crying at village fair"),
   S("dogesh","बकरी दीदी, रोओ मत। आखिरी बार कहाँ देखा था?","Bakri Didi, roo mat. Aakhri baar kahan dekha tha?","hero dog asking goat at fair"),
   S("goat","झूले के पास... लाल टोपी पहनी है उसने।","Jhoole ke paas... laal topi pehni hai usne.","fair swings crowd animals"),
   S("cat","मैं ऊँची जगह से देखती हूँ! वहाँ लाल टोपी दिखी!","Main unchi jagah se dekhti hun! Wahan laal topi dikhi!","cat on rooftop spotting kid goat"),
   S("monkey","मैं पेड़ से पेड़ कूदकर वहाँ पहुँचता हूँ!","Main ped se ped koodkar wahan pahunchta hun!","monkey jumping trees at fair"),
   S("rabbit","मिल गया! बच्चा मिठाई की दुकान पर है!","Mil gaya! Bachcha mithai ki dukaan par hai!","baby goat at sweet stall"),
   S("goat","मेरा बच्चा! धन्यवाद डॉगेश भाई!","Mera bachcha! Dhanyavaad Dogesh Bhai!","goat hugging baby goat"),
   S("dogesh","मुसीबत में घबराओ मत, सोचो और साथ लो!","Musibat mein ghabrao mat, socho aur saath lo!","hero with reunited family at fair")]},
 {"title": "Safai Wala Gaon", "moral": "Safai aadhi sehat hai.",
  "scenes": [
   S("narrator","गाँव में कचरा फैला था, सब बीमार पड़ रहे थे।","Gaon mein kachra faila tha, sab bimar pad rahe the.","dirty village street garbage animals coughing"),
   S("turtle","मेरी दुकान के सामने भी कचरा है...","Meri dukaan ke samne bhi kachra hai...","turtle sad at dirty chai stall"),
   S("dogesh","आज से सफ़ाई अभियान! सब झाड़ू उठाओ!","Aaj se safai abhiyan! Sab jhadu uthao!","hero dog with broom leading cleaning"),
   S("bull","मैं कचरे की गाड़ी खींचूँगा!","Main kachre ki gaadi kheenchunga!","bull pulling garbage cart"),
   S("rabbit","मैं बोतलें इकट्ठा करता हूँ!","Main botalen ikattha karta hun!","rabbit collecting bottles"),
   S("elephant","मैं पानी से सड़क धो देता हूँ!","Main paani se sadak dho deta hun!","elephant spraying water on street"),
   S("cat","वाह! गाँव कितना सुंदर लग रहा है!","Wah! Gaon kitna sundar lag raha hai!","clean beautiful village flowers"),
   S("dogesh","साफ़ गाँव, स्वस्थ गाँव! ये हम सबकी ज़िम्मेदारी है!","Saaf gaon, swasth gaon! Ye hum sabki zimmedari hai!","clean village celebration")]},
 {"title": "Budhe Dada Ki Lathi", "moral": "Buzurgo ka samman karo.",
  "scenes": [
   S("monkey","हा हा! कछुआ दादा कितने धीरे चलते हैं!","Ha ha! Kachua Dada kitne dheere chalte hain!","monkey laughing at old turtle walking"),
   S("dogesh","बंदर मामा! बुज़ुर्गों का मज़ाक नहीं उड़ाते।","Bandar Mama! Buzurgon ka mazak nahi udate.","hero dog scolding monkey gently"),
   S("turtle","कोई बात नहीं बेटा, बुढ़ापा सब पर आता है।","Koi baat nahi beta, budhapa sab par aata hai.","turtle smiling kindly with walking stick"),
   S("narrator","तभी बंदर मामा पेड़ से गिरकर चोट खा बैठे।","Tabhi Bandar Mama ped se girkar chot kha baithe.","monkey fallen from tree holding leg"),
   S("turtle","आओ बेटा, मेरी लाठी लो और गरम चाय पियो।","Aao beta, meri lathi lo aur garam chai piyo.","turtle helping monkey with stick and chai"),
   S("monkey","दादा, आप कितने अच्छे हैं... माफ़ कर दो।","Dada, aap kitne achhe hain... maaf kar do.","monkey apologising to turtle"),
   S("rabbit","दादा की चाय और दादा का दिल, दोनों गरम!","Dada ki chai aur Dada ka dil, dono garam!","rabbit smiling at chai stall"),
   S("dogesh","बुज़ुर्गों का सम्मान ही हमारी पहचान है!","Buzurgon ka samman hi hamari pehchan hai!","hero and turtle together respectfully")]},
 {"title": "Sone Ka Sikka", "moral": "Imaandari sabse badi daulat hai.",
  "scenes": [
   S("rabbit","वाह! रास्ते में सोने का सिक्का मिला!","Wah! Raaste mein sone ka sikka mila!","rabbit kid finding gold coin on path"),
   S("fox","चुपचाप रख लो, किसी को मत बताओ!","Chupchap rakh lo, kisi ko mat batao!","fox whispering to rabbit"),
   S("dogesh","चोटू, ये सिक्का किसी का खोया होगा।","Chotu, ye sikka kisi ka khoya hoga.","hero dog advising rabbit"),
   S("rabbit","लेकिन... मैं इससे बहुत खिलौने ले सकता था...","Lekin... main isse bahut khilone le sakta tha...","rabbit looking at coin sadly"),
   S("hen","मेरा सिक्का! बच्चों की दवाई के लिए था!","Mera sikka! Bachchon ki dawai ke liye tha!","hen searching ground worried"),
   S("rabbit","मुर्गी माँ, ये आपका सिक्का है। लीजिए।","Murgi Maa, ye aapka sikka hai. Lijiye.","rabbit giving coin to hen"),
   S("hen","धन्यवाद बेटा! तुम बहुत ईमानदार हो।","Dhanyavaad beta! Tum bahut imaandar ho.","hen blessing rabbit"),
   S("dogesh","ईमानदारी का इनाम सोने से बड़ा होता है!","Imaandari ka inaam sone se bada hota hai!","hero praising rabbit, village happy")]},
 {"title": "Ped Lagao, Jeevan Bachao", "moral": "Ped lagana matlab bhavishya bachana.",
  "scenes": [
   S("bull","इस पेड़ को काटकर दुकान बनाऊँगा!","Is ped ko kaatkar dukaan banaunga!","bull with axe near big banyan tree"),
   S("rabbit","नहीं! इस पेड़ पर चिड़ियों का घर है!","Nahi! Is ped par chidiyon ka ghar hai!","rabbit protecting tree, birds nest"),
   S("dogesh","भैंसा भाई, पेड़ हमें छाँव और हवा देता है।","Bhainsa Bhai, ped humein chhanv aur hawa deta hai.","hero dog under banyan tree"),
   S("turtle","मेरी दुकान की छाँव भी इसी पेड़ से है बेटा।","Meri dukaan ki chhanv bhi isi ped se hai beta.","turtle chai stall under tree shade"),
   S("dogesh","दुकान वहाँ बनाओ, और हम दस नए पेड़ लगाएँगे!","Dukaan wahan banao, aur hum dus naye ped lagayenge!","hero showing empty plot"),
   S("elephant","मैं पौधों को पानी दूँगा रोज़!","Main paudhon ko paani dunga roz!","elephant watering saplings"),
   S("bull","ठीक है, मैं भी पेड़ लगाऊँगा!","Thik hai, main bhi ped lagaunga!","bull planting sapling"),
   S("dogesh","एक पेड़ लगाओ, सौ साँसें बचाओ!","Ek ped lagao, sau saansein bachao!","green village many trees celebration")]},
 {"title": "Dost Ki Pariksha", "moral": "Sacha dost mushkil mein saath deta hai.",
  "scenes": [
   S("monkey","डॉगेश भाई, मुझे शहर जाना है, पैसे दे दो!","Dogesh Bhai, mujhe shahar jana hai, paise de do!","monkey asking hero for money"),
   S("dogesh","पैसे नहीं, लेकिन काम दिला देता हूँ।","Paise nahi, lekin kaam dila deta hun.","hero dog offering work at chai stall"),
   S("monkey","काम? मैं तो मज़े करने जा रहा था...","Kaam? Main to maze karne ja raha tha...","monkey disappointed"),
   S("narrator","कुछ दिन बाद बंदर मामा बीमार पड़ गए।","Kuch din baad Bandar Mama bimar pad gaye.","monkey sick in bed village house"),
   S("dogesh","दोस्त, मैं आ गया। दवाई और खाना लाया हूँ।","Dost, main aa gaya. Dawai aur khana laya hun.","hero bringing medicine and food"),
   S("turtle","गरम अदरक चाय पियो बेटा, ठीक हो जाओगे।","Garam adrak chai piyo beta, thik ho jaoge.","turtle giving ginger chai"),
   S("monkey","सच्चा दोस्त वही जो मुसीबत में आए। धन्यवाद!","Sacha dost wahi jo musibat mein aaye. Dhanyavaad!","monkey recovered hugging hero"),
   S("dogesh","दोस्ती पैसे से नहीं, दिल से निभाई जाती है!","Dosti paise se nahi, dil se nibhai jati hai!","friends together sunset")]},
 {"title": "Chai Dukaan Ka Naya Board", "moral": "Mehnat aur lagan se sapne pure hote hain.",
  "scenes": [
   S("turtle","मेरी दुकान का बोर्ड टूट गया, ग्राहक कम हो गए।","Meri dukaan ka board toot gaya, grahak kam ho gaye.","old broken chai stall signboard"),
   S("dogesh","दादा, आज हम आपकी दुकान को नया रूप देंगे!","Dada, aaj hum aapki dukaan ko naya roop denge!","hero with paint and tools"),
   S("cat","मैं बोर्ड पर सुंदर रंग भरती हूँ!","Main board par sundar rang bharti hun!","cat painting signboard"),
   S("bull","मैं नई बेंच और मेज़ बनाता हूँ!","Main nayi bench aur mez banata hun!","bull carpentry making benches"),
   S("rabbit","मैं फूलों से दुकान सजाता हूँ!","Main phoolon se dukaan sajata hun!","rabbit decorating with flowers"),
   S("narrator","शाम तक दुकान चमक उठी, भीड़ लग गई!","Shaam tak dukaan chamak uthi, bheed lag gayi!","beautiful renovated chai stall crowd"),
   S("turtle","तुम सब मेरे बच्चे हो, धन्यवाद!","Tum sab mere bachche ho, dhanyavaad!","turtle emotional happy"),
   S("dogesh","मिलकर मेहनत करो, हर सपना पूरा होगा!","Milkar mehnat karo, har sapna pura hoga!","grand opening celebration chai stall")]},
]

def story_for_date(today=None):
    if today is None:
        s = os.environ.get("DOGESH_DATE", "")
        try:
            today = datetime.date.fromisoformat(s) if s else datetime.date.today()
        except ValueError:
            today = datetime.date.today()
    return STORIES[today.toordinal() % len(STORIES)], today

def youtube_metadata(today=None):
    # Viral formula: emotion/conflict age, 1 emoji, 3 hashtag, playlist,
    # catchphrase, AI transparency (viral_plan.py)
    from viral_plan import CATCHPHRASE, HASHTAGS, PLAYLISTS
    story, day = story_for_date(today)
    title = f"{story['title']} 😱 Phir Dogesh Aaya! | Dogesh Bhai Hindi Kahani #Shorts"[:100]
    desc = (f"{hook_text(story)}\n"
            f"{story['title']} — Dogesh Bhai ki nayi Hindi moral kahani!\n"
            f"Seekh: {story['moral']}\n"
            f'"{CATCHPHRASE}"\n'
            "Roz nayi kahani ke liye subscribe karo! 🐶\n"
            "Playlist: " + " | ".join(PLAYLISTS) + "\n\n"
            + " ".join(HASHTAGS) + "\n\nAI-generated animated story.")
    tags = ["dogesh bhai", "hindi kahani", "moral story", "animal cartoon",
            "desi kahani", "cartoon kahani", "bachchon ki kahani",
            "shorts", story["title"].lower()]
    return title, desc, tags

if __name__ == "__main__":
    st, day = story_for_date()
    print(day, st["title"], len(st["scenes"]), "scenes")
    print(youtube_metadata()[0])
