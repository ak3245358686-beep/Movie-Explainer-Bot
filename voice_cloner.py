import os
import json
import asyncio
import edge_tts

async def generate_voiceovers():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    target_lang = os.environ.get("TARGET_LANGUAGE", "Bengali").lower()
    os.makedirs("audios", exist_ok=True)

    if "hindi" in target_lang:
        voice = "hi-IN-MadhurNeural"
    elif "english" in target_lang:
        voice = "en-US-ChristopherNeural"
    else:
        voice = "bn-BD-PradeepNeural"

    print(f"Generating High-Energy Cinematic Voiceover ({voice})...")

    for i, scene in enumerate(scenes):
        text = scene.get("narration", "").strip()
        mood = scene.get("mood", "epic").lower()
        out_path = f"audios/part_{i}.mp3"

        if not text:
            continue

        # অ্যাকশন ও এপিক দৃশ্যে পাঞ্চি গতি, হরর/সাসপেন্সে গভীর গাম্ভীর্য
        if mood in ["epic", "action"]:
            rate = "+9%"
            pitch = "+2Hz"
        elif mood in ["horror", "suspense", "thriller"]:
            rate = "+2%"
            pitch = "-3Hz"
        else:
            rate = "+4%"
            pitch = "+0Hz"

        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        await communicate.save(out_path)
        if (i + 1) % 15 == 0 or (i + 1) == len(scenes):
            print(f"Voice progress: {i+1}/{len(scenes)} clips ready")

if __name__ == "__main__":
    asyncio.run(generate_voiceovers())
