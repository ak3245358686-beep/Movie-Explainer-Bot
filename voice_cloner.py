import json
import os
import re
import asyncio
import edge_tts

async def generate_voices():
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    detected_mood = scenes[0].get("mood", "thriller").lower() if scenes else "thriller"
    print(f"Detected Movie Mood: {detected_mood.upper()}")

    if selected_lang == "English":
        voice_name = "en-US-AndrewNeural"
    elif selected_lang == "Hindi":
        voice_name = "hi-IN-MadhurNeural"
    else:
        voice_name = "bn-BD-PradeepNeural"

    if "horror" in detected_mood:
        rate = "-7%"
        pitch = "-9Hz"
    elif "comedy" in detected_mood:
        rate = "+6%"
        pitch = "+3Hz"
    else:
        rate = "-3%"
        pitch = "-5Hz"

    os.makedirs("audios", exist_ok=True)

    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.mp3"
        raw_text = scene["narration"].strip()
        natural_text = re.sub(r'[।\.!?]+', '... ', raw_text)
        natural_text = natural_text.replace(",", ", ")

        current_rate = "-4%" if (i == 0 and "horror" in detected_mood) else rate

        print(f"Generating {detected_mood} voice ({selected_lang}) for scene {i+1}...")
        communicate = edge_tts.Communicate(
            natural_text,
            voice_name,
            rate=current_rate,
            pitch=pitch,
            volume="+18%"
        )
        await communicate.save(output_file)

    print("All natural thriller voice clips generated successfully!")

if __name__ == "__main__":
    asyncio.run(generate_voices())
