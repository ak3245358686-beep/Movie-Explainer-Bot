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
        lang_instruction = "You are a top YouTube movie explainer for 'Skash Explains'. Narrate with emotion, suspense, and clarity."
    elif selected_lang == "Hindi":
        intro_line = "हेलो दोस्तों, स्वागत है आपका Skash Explains में! आज हम एक ऐसी सस्पेंस से भरी कहानी जानने जा रहे हैं जो आपके होश उड़ा देगी।"
        lang_instruction = "तुम 'Skash Explains' चैनल के एक लोकप्रिय यूट्यूबर हो। सस्पेंस बनाए रखते हुए बेहद दिलचस्प हिंदी में कहानी सुनाओ।"
    else:
        intro_line = "হ্যালো বন্ধুরা, স্বাগতম আপনাদের প্রিয় চ্যানেল Skash Explains-এ! আজকে আমরা এমন একটি টানটান উত্তেজনার মুভি নিয়ে কথা বলতে যাচ্ছি, যার পরতে পরতে লুকিয়ে আছে রহস্য।"
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন জনপ্রিয় ইউটিউব মুভি এক্সপ্লেইনার। দর্শকদের সাথে গল্প করার মতো সহজ, আবেগপূর্ণ এবং সাসপেন্সভরা বাংলায় মুভিটি ব্যাখ্যা করো।"

    prompt = f"""
    {lang_instruction}
    পুরো মুভিটি দেখে নিখুঁতভাবে স্ক্রিপ্ট তৈরি করো।

    অত্যন্ত গুরুত্বপূর্ণ নিয়মাবলি (একটিও বাদ দেওয়া যাবে না):
    ১. আউটপুট শুধুমাত্র একটি ভ্যালিড JSON লিস্ট ফরম্যাটে দিবে। কোনো বাড়তি কথা বা মার্কডাউন লিখবে না।
    ২. মুভির একদম শুরুর টাইটেল/ক্রেডিট সিন এবং শেষের ক্রেডিট সিন সম্পূর্ণ বাদ দিবে।
    ৩. **সাসপেন্স ও স্পয়লার নিয়ম:** মুভির আসল ভিলেন বা চোরের মুখোশ যদি শেষে উন্মোচিত হয়, তবে শুরুর দিকে তার আসল পরিচয় একদমই বলবে না! দর্শক যেন সাসপেন্সে থাকে। ইন্ট্রোতেও কোনো স্পয়লার দৃশ্য ব্যবহার করবে না।
    ৪. **প্রথম দৃশ্য (Scene 1 - Hook & Intro):** মুভির শুরুর দিকের রহস্যময় বা উত্তেজনাকর একটি দৃশ্য (স্পয়লার ছাড়া) দেখিয়ে ২ লাইনে কৌতূহল তৈরি করবে এবং সাথে বলবে: "{intro_line}"।
    ৫. **ক্যারেক্টার ও দৃশ্যের মিল:** তুমি যখন যে চরিত্র (Character) বা ঘটনা নিয়ে কথা বলবে, `start_time` ("HH:MM:SS") অবশ্যই ভিডিওর ঠিক সেই সেকেন্ডে হতে হবে যেখানে ওই চরিত্রটিকে স্পষ্ট দেখা যাচ্ছে বা ওই ঘটনাটি ঘটছে।
    ৬. ২য় দৃশ্য থেকে শেষ পর্যন্ত পুরো গল্পটি ধারাবাহিকভাবে ও সুন্দরভাবে শেষ করার জন্য মোট ৪৫ থেকে ৫০টি সিন (Scenes) তৈরি করবে। প্রতিটি `narration` ৩-৪টি পূর্ণ বাক্যে (প্রায় ৪০-৫০ শব্দ) হবে।

    JSON ফরম্যাট উদাহরণ:
    [
      {{"start_time": "00:05:12", "narration": "একটি নির্জন রাতে হঠাৎ ঘটে যায় এক অবিশ্বাস্য ঘটনা, যা বদলে দেয় সবার জীবন! {intro_line}"}},
      {{"start_time": "00:02:15", "narration": "সিনেমার শুরুতেই আমরা দেখতে পাই আমাদের গল্পের প্রধান চরিত্র আরিয়ানকে, যে..."}}
    ]
    """

    models_to_try = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.0-flash"]
    response = None

    for attempt in range(12):
        current_model = models_to_try[attempt % len(models_to_try)]
        try:
            print(f"Generating spoiler-free {selected_lang} script using {current_model} (Attempt {attempt+1}/12)...")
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
    print("Spoiler-free character-synced script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
