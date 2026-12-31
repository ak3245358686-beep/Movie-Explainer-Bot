import json
import os
from TTS.api import TTS

def clone_voices():
    os.environ["COQUI_TOS_AGREED"] = "1"
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

    selected_lang = os.environ.get("LANGUAGE", "Bangla")
    
    # ভাষা অনুযায়ী সঠিক ল্যাঙ্গুয়েজ কোড সেট করা
    if selected_lang == "English":
        lang_code = "en"
    else:
        # XTTS-v2 তে বাংলা ও হিন্দি উভয়ের জন্য 'hi' সবচেয়ে ভালো কাজ করে
        lang_code = "hi"

    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("audios", exist_ok=True)

    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.wav"
        print(f"Generating your cloned voice ({selected_lang}) for scene {i+1}...")
        
        tts.tts_to_file(
            text=scene["narration"],
            speaker_wav="my_voice.wav",
            language=lang_code,
            file_path=output_file
        )
    print("All voice clips generated successfully!")

if __name__ == "__main__":
    clone_voices()
