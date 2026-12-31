import json
import os
from TTS.api import TTS

def clone_voices():
    # কোকি (Coqui) XTTS-v2 মডেল লোড করা হচ্ছে (যা ভয়েস ক্লোন করতে পারে)
    os.environ["COQUI_TOS_AGREED"] = "1"
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    
    with open("script.json", "r", encoding="utf-8") as f:
        scenes = json.load(f)
        
    os.makedirs("audios", exist_ok=True)
    
    for i, scene in enumerate(scenes):
        output_file = f"audios/part_{i}.wav"
        print(f"Generating your cloned voice for scene {i+1}...")
        
        # তোমার my_voice.wav স্যাম্পল থেকে ভয়েস কপি করে অডিও বানানো
        tts.tts_to_file(
            text=scene["narration"],
            speaker_wav="my_voice.wav",
            language="hi", # XTTS-v2 তে বাংলা স্ক্রিপ্ট পড়ার জন্য এটি সবচেয়ে কাছাকাছি কাজ করে
            file_path=output_file
        )
    print("All voice clips generated successfully!")

if __name__ == "__main__":
    clone_voices()
