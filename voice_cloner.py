import asyncio
import json
import os
import re
import edge_tts
from gtts import gTTS

# অপ্রয়োজনীয় সিম্বল ও ইমোজি পরিষ্কার করার ফাংশন
def clean_text(text):
    # শুধুমাত্র বাংলা, ইংরেজি অক্ষর, সংখ্যা এবং সাধারণ বিরামচিহ্ন রাখবে
    cleaned = re.sub(r'[^\u0980-\u09FFa-zA-Z0-9\s.,!?।\'"-]', '', text)
    return cleaned.strip()

async def generate_single_voice(text, out_path, voice="bn-BD-PradeepNeural"):
    cleaned_text = clean_text(text)
    if not cleaned_text:
        cleaned_text = "পরবর্তী দৃশ্য।"

    # ১ম চেষ্টা: edge-tts (সর্বোচ্চ ৩ বার চেষ্টা করবে)
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(cleaned_text, voice)
            await communicate.save(out_path)
            # ফাইল তৈরি হয়েছে এবং সাইজ ০ এর বেশি কি না তা যাচাই
            if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True
        except Exception as e:
            print(f"edge-tts attempt {attempt + 1} failed: {e}")
            await asyncio.sleep(2)

    # ২য় চেষ্টা (ব্যাকআপ): edge-tts ফেইল করলে gTTS ব্যবহার করবে
    print(f"Switching to gTTS backup for: {out_path}")
    try:
        tts = gTTS(text=cleaned_text, lang='bn')
        tts.save(out_path)
        return True
    except Exception as e:
        print(f"gTTS also failed: {e}")
        return False

async def generate_voiceovers():
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("voiceovers", exist_ok=True)

    for i, scene in enumerate(scenes):
        # আপনার script.json এ টেক্সটের কী (key) নাম 'text' বা 'narration' হতে পারে
        text = scene.get("text") or scene.get("narration") or scene.get("voiceover", "")
        out_path = f"voiceovers/scene_{i}.mp3"
        
        print(f"Generating voice for scene {i+1}/{len(scenes)}...")
        await generate_single_voice(text, out_path)

if __name__ == "__main__":
    asyncio.run(generate_voiceovers())
