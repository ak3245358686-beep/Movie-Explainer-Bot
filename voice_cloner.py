import asyncio
import json
import os
import re
import subprocess
import edge_tts
from gtts import gTTS

def clean_and_humanize_text(text):
    # অপ্রয়োজনীয় সিম্বল বাদ দেওয়া
    cleaned = re.sub(r'[^\u0980-\u09FF\u0900-\u097Fa-zA-Z0-9\s.,!?।\'"-]', '', text)
    # বাংলা দাঁড়ি ও কমার পর সামান্য বিরতির (pause) জন্য স্পেস সমন্বয়
    cleaned = cleaned.replace("।", "। ").replace(",", ", ")
    return re.sub(r'\s+', ' ', cleaned).strip()

def enhance_voice_studio_quality(raw_path, final_path):
    """ভয়েসে দামি মাইক্রোফোনের মতো ভারী বেস (Bass) এবং ক্লিয়ারিটি যোগ করে"""
    cmd = [
        "ffmpeg", "-y", "-i", raw_path,
        "-af", "highpass=f=80,lowpass=f=12000,equalizer=f=120:t=q:w=1:g=4,acompressor=threshold=-18dB:ratio=3:attack=5:release=50",
        "-c:a", "libmp3lame", "-b:a", "192k", final_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode == 0 and os.path.exists(final_path):
        os.remove(raw_path)
    else:
        os.replace(raw_path, final_path)

async def generate_voiceovers():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    target_lang = os.environ.get("TARGET_LANGUAGE", "Bengali").lower()
    os.makedirs("audios", exist_ok=True)

    if "hindi" in target_lang:
        voice, gtts_lang = "hi-IN-MadhurNeural", "hi"
    elif "english" in target_lang:
        voice, gtts_lang = "en-US-ChristopherNeural", "en"
    else:
        voice, gtts_lang = "bn-BD-PradeepNeural", "bn"

    print(f"Generating Studio-Grade Cinematic Voiceover ({voice})...")

    for i, scene in enumerate(scenes):
        raw_text = scene.get("narration", "").strip()
        text = clean_and_humanize_text(raw_text)
        mood = scene.get("mood", "epic").lower()
        
        temp_path = f"audios/temp_{i}.mp3"
        out_path = f"audios/part_{i}.mp3"

        if not text:
            continue

        # মানুষের মতো স্বাভাবিক গতি ও গাম্ভীর্য
        if mood in ["epic", "action"]:
            rate, pitch = "+5%", "-2Hz"
        elif mood in ["horror", "suspense", "thriller"]:
            rate, pitch = "+1%", "-4Hz"
        else:
            rate, pitch = "+3%", "-1Hz"

        success = False
        for attempt in range(3):
            try:
                communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
                await communicate.save(temp_path)
                if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                    success = True
                    break
            except Exception as e:
                print(f"Scene {i+1} attempt {attempt+1} failed: {e}")
                await asyncio.sleep(2)

        if not success:
            try:
                tts = gTTS(text=text, lang=gtts_lang)
                tts.save(temp_path)
                success = True
            except Exception as e:
                print(f"Scene {i+1} gTTS backup failed: {e}")

        if success:
            enhance_voice_studio_quality(temp_path, out_path)

        if (i + 1) % 15 == 0 or (i + 1) == len(scenes):
            print(f"Studio Voice progress: {i+1}/{len(scenes)} clips ready")

if __name__ == "__main__":
    asyncio.run(generate_voiceovers())
