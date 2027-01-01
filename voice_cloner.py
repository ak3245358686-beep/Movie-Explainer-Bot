import os
import json
import asyncio
import edge_tts

async def generate_voiceovers():
    if not os.path.exists("script.json"):
        raise FileNotFoundError("script.json পাওয়া যায়নি!")

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    target_lang = os.environ.get("TARGET_LANGUAGE", "Bengali").lower()
    os.makedirs("audios", exist_ok=True)

    # ভাষা অনুযায়ী সেরা ও স্পষ্ট ভয়েস নির্বাচন
    if "hindi" in target_lang:
        voice = "hi-IN-MadhurNeural"
    elif "english" in target_lang:
        voice = "en-US-ChristopherNeural"
    else:
        # বাংলা গল্প বলার জন্য সেরা গভীর কণ্ঠ (মেয়ে কণ্ঠ চাইলে 'bn-BD-NabanitaNeural' দিন)
        voice = "bn-BD-PradeepNeural"

    print(f"Generating cinematic voiceovers using {voice} for {len(scenes)} scenes...")

    for i, scene in enumerate(scenes):
        text = scene.get("narration", "").strip()
        mood = scene.get("mood", "thriller").lower()
        out_path = f"audios/part_{i}.mp3"

        if not text:
            continue

        # মুড অনুযায়ী কণ্ঠের গতি ও গাম্ভীর্য পরিবর্তন
        if mood in ["horror", "suspense"]:
            rate = "-4%"
            pitch = "-4Hz"
        elif mood in ["action", "thriller"]:
            rate = "+6%"
            pitch = "+1Hz"
        elif mood == "emotional":
            rate = "-6%"
            pitch = "-2Hz"
        else:
            rate = "+2%"
            pitch = "+0Hz"

        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await communicate.save(out_path)
        print(f"Saved audio {i+1}/{len(scenes)} [{mood}] -> {out_path}")

if __name__ == "__main__":
    asyncio.run(generate_voiceovers())
