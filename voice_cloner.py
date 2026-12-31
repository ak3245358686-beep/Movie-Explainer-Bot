import json
import os
import asyncio
import edge_tts

async def generate_voices():
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    if selected_lang == "English":
        voice_name = "en-US-AndrewNeural"
    elif selected_lang == "Hindi":
        voice_name = "hi-IN-MadhurNeural"
    else:
        voice_name = "bn-BD-PradeepNeural"

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("audios", exist_ok=True)

    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.mp3"
        print(f"Generating natural human-paced voice ({selected_lang}) for scene {i+1}/{len(scenes)}...")
        communicate = edge_tts.Communicate(
            scene["narration"],
            voice_name,
            rate="+0%",
            pitch="+0Hz",
            volume="+10%"
        )
        await communicate.save(output_file)

    print("All natural human-paced voice clips generated!")

if __name__ == "__main__":
    asyncio.run(generate_voices())
