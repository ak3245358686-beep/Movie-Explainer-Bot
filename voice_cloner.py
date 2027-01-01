import json
import os
import asyncio
import edge_tts

async def generate_voices():
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    if selected_lang == "English":
        voice_name = "en-US-AndrewNeural"
        rate = "+4%"
        pitch = "-1Hz"
    elif selected_lang == "Hindi":
        voice_name = "hi-IN-MadhurNeural"
        rate = "+5%"
        pitch = "+0Hz"
    else:
        voice_name = "bn-BD-PradeepNeural"
        rate = "+6%"
        pitch = "-1Hz"

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("audios", exist_ok=True)

    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.mp3"
        text_to_speak = scene["narration"].strip()
        
        # প্রথম সিন (Intro)-তে দর্শকদের আকর্ষণ ধরে রাখতে ভয়েস সামান্য প্রাণবন্ত ও দ্রুত রাখা হয়েছে
        current_rate = "+8%" if i == 0 else rate
        
        print(f"Generating pro YouTuber voice ({selected_lang}) for scene {i+1}/{len(scenes)}...")
        communicate = edge_tts.Communicate(
            text_to_speak,
            voice_name,
            rate=current_rate,
            pitch=pitch,
            volume="+15%"
        )
        await communicate.save(output_file)

    print("All natural human-paced pro voice clips generated successfully!")

if __name__ == "__main__":
    asyncio.run(generate_voices())
