import asyncio
import json
import os
import re
import edge_tts
from gtts import gTTS

def clean_text(text):
    # বাংলা, হিন্দি, ইংরেজি অক্ষর, সংখ্যা ও সাধারণ বিরামচিহ্ন ছাড়া অপ্রয়োজনীয় সিম্বল/ইমোজি বাদ দেবে
    cleaned = re.sub(r'[^\u0980-\u09FF\u0900-\u097Fa-zA-Z0-9\s.,!?।\'"-]', '', text)
    return cleaned.strip()

async def generate_voiceovers():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    target_lang = os.environ.get("TARGET_LANGUAGE", "Bengali").lower()
    os.makedirs("audios", exist_ok=True)

    # ভাষা অনুযায়ী ভয়েস ও গুগল টিটিএস ল্যাঙ্গুয়েজ কোড নির্বাচন
    if "hindi" in target_lang:
        voice = "hi-IN-MadhurNeural"
        gtts_lang = "hi"
    elif "english" in target_lang:
        voice = "en-US-ChristopherNeural"
        gtts_lang = "en"
    else:
        voice = "bn-BD-PradeepNeural"
        gtts_lang = "bn"

    print(f"Generating High-Energy Cinematic Voiceover ({voice})...")

    for i, scene in enumerate(scenes):
        raw_text = scene.get("narration", "").strip()
        text = clean_text(raw_text)
        mood = scene.get("mood", "epic").lower()
        out_path = f"audios/part_{i}.mp3"

        if not text:
            continue

        # মুড অনুযায়ী কণ্ঠের গতি ও গাম্ভীর্য পরিবর্তন
        if mood in ["epic", "action"]:
            rate = "+8%"
            pitch = "-2Hz"
        elif mood in ["horror", "suspense", "thriller"]:
            rate = "+2%"
            pitch = "-3Hz"
        else:
            rate = "+4%"
            pitch = "+0Hz"

        success = False

        # ১ম চেষ্টা: edge-tts (সর্বোচ্চ ৩ বার চেষ্টা করবে)
        for attempt in range(3):
            try:
                communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
                await communicate.save(out_path)
                if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                    success = True
                    break
            except Exception as e:
                print(f"Scene {i+1} edge-tts attempt {attempt+1} failed: {e}")
                await asyncio.sleep(2)

        # ২য় চেষ্টা (ব্যাকআপ): edge-tts ব্লক থাকলে বা ফেইল করলে gTTS ব্যবহার করবে
        if not success:
            print(f"Switching to gTTS backup for scene {i+1}...")
            try:
                tts = gTTS(text=text, lang=gtts_lang)
                tts.save(out_path)
                success = True
            except Exception as e:
                print(f"Scene {i+1} gTTS backup also failed: {e}")

        if (i + 1) % 15 == 0 or (i + 1) == len(scenes):
            print(f"Voice progress: {i+1}/{len(scenes)} clips ready")

if __name__ == "__main__":
    asyncio.run(generate_voiceovers())
