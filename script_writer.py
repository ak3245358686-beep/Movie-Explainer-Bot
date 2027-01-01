import os
import time
import subprocess
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    print("Creating lightweight visual-audio preview for exact character & scene sync...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "movie.mp4",
        "-vf", "scale=256:-2,fps=1",
        "-c:v", "libx264", "-crf", "36", "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "24k", "-ac", "1",
        "movie_preview.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Uploading movie preview to Gemini...")
    video_file = client.files.upload(file="movie_preview.mp4")

    while video_file.state.name == "PROCESSING":
        time.sleep(5)
        video_file = client.files.get(name=video_file.name)

    if selected_lang == "English":
        intro_line = "Hey guys, welcome back to Skash Explains! Today we are diving into a gripping story that will keep you hooked till the very last second."
        lang_instruction = "You are a top YouTube movie explainer for 'Skash Explains'. Match the exact genre mood (spooky for horror, lively for comedy, intense for thriller)."
    elif selected_lang == "Hindi":
        intro_line = "हेलो दोस्तों, स्वागत है आपका Skash Explains में! आज हम एक ऐसी कहानी जानने जा रहे हैं जो आपके होश उड़ा देगी।"
        lang_instruction = "तुम 'Skash Explains' चैनल के एक लोकप्रिय यूट्यूबर हो। फिल्म के मूड (हॉरर, कॉमेडी या थ्रिलर) के अनुसार बेहद दिलचस्प हिंदी में कहानी सुनाओ।"
    else:
        intro_line = "হ্যালো বন্ধুরা, স্বাগতম আপনাদের প্রিয় চ্যানেল Skash Explains-এ! আজকে আমরা এমন একটি অসাধারণ মুভি নিয়ে কথা বলতে যাচ্ছি, যার পরতে পরতে লুকিয়ে আছে চমক।"
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন জনপ্রিয় ইউটিউব মুভি এক্সপ্লেইনার। মুভির ধরন অনুযায়ী (হরর হলে গা ছমছমে ও রহস্যময়, কমেডি হলে মজার ও প্রাণবন্ত, আর অ্যাকশন/থ্রিলার হলে টানটান উত্তেজনার ভাষায়) সহজ ও আবেগপূর্ণ বাংলায় গল্পটি বলো।"

    prompt = f"""
    {lang_instruction}
    পুরো মুভিটি দেখে নিখুঁতভাবে স্ক্রিপ্ট তৈরি করো।

    অত্যন্ত গুরুত্বপূর্ণ নিয়মাবলি (একটিও বাদ দেওয়া যাবে না):
    ১. আউটপুট শুধুমাত্র একটি ভ্যালিড JSON লিস্ট ফরম্যাটে দিবে। কোনো বাড়তি কথা বা মার্কডাউন লিখবে না।
    ২. মুভির ধরন বুঝে প্রতিটি অবজেক্টে `"mood"` ফিল্ড রাখবে, যার মান হবে শুধুমাত্র `"horror"`, `"comedy"`, অথবা `"thriller"` এর মধ্যে যেকোনো একটি।
    ৩. মুভির একদম শুরুর টাইটেল/ক্রেডিট সিন এবং শেষের ক্রেডিট সিন সম্পূর্ণ বাদ দিবে।
    ৪. **সাসপেন্স ও স্পয়লার নিয়ম:** মুভির আসল ভিলেন বা রহস্য যদি শেষে উন্মোচিত হয়, তবে শুরুর দিকে তা একদমই বলবে না! দর্শক যেন সাসপেন্সে থাকে।
    ৫. **প্রথম দৃশ্য (Scene 1 - Hook & Intro):** মুভির শুরুর দিকের আকর্ষণীয় একটি দৃশ্য (স্পয়লার ছাড়া) দেখিয়ে ২ লাইনে কৌতূহল তৈরি করবে এবং সাথে বলবে: "{intro_line}"।
    ৬. **ক্যারেক্টার ও দৃশ্যের মিল:** তুমি যখন যে চরিত্র বা ঘটনা নিয়ে কথা বলবে, `start_time` ("HH:MM:SS") অবশ্যই ভিডিওর ঠিক সেই সেকেন্ডে হতে হবে যেখানে ওই চরিত্র বা ঘটনাটি ঘটছে।
    ৭. ২য় দৃশ্য থেকে শেষ পর্যন্ত পুরো গল্পটি ধারাবাহিকভাবে শেষ করার জন্য মোট ৪৫ থেকে ৫০টি সিন (Scenes) তৈরি করবে। প্রতিটি `narration` ৩-৪টি পূর্ণ বাক্যে (প্রায় ৪০-৫০ শব্দ) হবে।

    JSON ফরম্যাট উদাহরণ:
    [
      {{"start_time": "00:05:12", "mood": "horror", "narration": "একটি নির্জন রাতে হঠাৎ ঘটে যায় এক অবিশ্বাস্য ঘটনা... {intro_line}"}},
      {{"start_time": "00:02:15", "mood": "horror", "narration": "সিনেমার শুরুতেই আমরা দেখতে পাই..."}}
    ]
    """

    models_to_try = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.0-flash"]
    response = None

    for attempt in range(12):
        current_model = models_to_try[attempt % len(models_to_try)]
        try:
            print(f"Generating auto-mood {selected_lang} script using {current_model} (Attempt {attempt+1}/12)...")
            response = client.models.generate_content(
                model=current_model,
                contents=[video_file, prompt]
            )
            break
        except Exception as e:
            wait_sec = 15 + (attempt * 3)
            print(f"Server busy ({e}), waiting {wait_sec}s before switching model...")
            time.sleep(wait_sec)

    if response is None:
        raise RuntimeError("Gemini models are temporarily overloaded. Please try again.")

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Auto-mood character-synced script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
