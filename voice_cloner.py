import json
import os
import asyncio
import edge_tts

async def generate_voices():
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    # স্ক্রিপ্ট থেকে স্বয়ংক্রিয়ভাবে মুভির মুড (horror / comedy / thriller) শনাক্ত করা
    detected_mood = scenes[0].get("mood", "thriller").lower() if scenes else "thriller"
    print(f"Detected Movie Mood: {detected_mood.upper()}")

    if selected_lang == "English":
        voice_name = "en-US-AndrewNeural"
    elif selected_lang == "Hindi":
        voice_name = "hi-IN-MadhurNeural"
    else:
        voice_name = "bn-BD-PradeepNeural"

    # মুড অনুযায়ী গলার স্বর (Pitch) ও গতি (Rate) অটো-অ্যাডজাস্টমেন্ট
    if "horror" in detected_mood:
        rate = "-4%"
        pitch = "-6Hz"
    elif "comedy" in detected_mood:
        rate = "+9%"
        pitch = "+3Hz"
    else:
        rate = "+6%"
        pitch = "-1Hz"

    os.makedirs("audios", exist_ok=True)

    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.mp3"
        text_to_speak = scene["narration"].strip()
        
        current_rate = "+2%" if (i == 0 and "horror" in detected_mood) else ("+8%" if i == 0 else rate)
        
        print(f"Generating {detected_mood} voice ({selected_lang}) for scene {i+1}/{len(scenes)}...")
        communicate = edge_tts.Communicate(
            text_to_speak,
            voice_name,
            rate=current_rate,
            pitch=pitch,
            volume="+15%"
        )
        await communicate.save(output_file)

    print("All auto-mood pro voice clips generated successfully!")

if __name__ == "__main__":
    asyncio.run(generate_voices())
