import os
import time
import subprocess
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    print("Creating lightweight visual+audio preview for exact frame sync...")
    subprocess.run([
        "ffmpeg", "-y", "-i", "movie.mp4",
        "-vf", "scale=360:-2,fps=1",
        "-c:v", "libx264", "-crf", "35", "-preset", "ultrafast",
        "-c:a", "aac", "-b:a", "24k", "-ac", "1",
        "movie_preview.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("Uploading movie preview to Gemini...")
    video_file = client.files.upload(file="movie_preview.mp4")

    while video_file.state.name == "PROCESSING":
        time.sleep(5)
        video_file = client.files.get(name=video_file.name)

    if selected_lang == "English":
        intro_line = "Hey guys, welcome back to Skash Explains. Today, I am going to tell you the complete story of an amazing thriller movie."
        lang_instruction = "You are a natural human storyteller for 'Skash Explains'. Tell the full story in natural, engaging English without sounding like a robot."
    elif selected_lang == "Hindi":
        intro_line = "हेलो दोस्तों, स्वागत है आपका स्काश एक्सप्लेन्स में। आज मैं आपको एक बेहद शानदार फिल्म की पूरी कहानी बताने जा रहा हूँ।"
        lang_instruction = "तुम 'Skash Explains' चैनल के एक नेचुरल ह्यूमन स्टोरीटेलर हो। पूरी कहानी को बहुत ही दिलचस्प और सरल हिंदी में समझाओ।"
    else:
        intro_line = "হ্যালো বন্ধুরা, কেমন আছেন সবাই? স্বাগতম আপনাদের প্রিয় চ্যানেল স্ক্যাশ এক্সপ্লেইনসে। আজ আমি আপনাদের দারুণ একটি মুভির পুরো গল্প বলতে যাচ্ছি।"
        lang_instruction = "তুমি 'Skash Explains' চ্যানেলের একজন বাস্তব মানুষ এবং দক্ষ গল্পকার। কোনো রোবট বা সংবাদ পাঠকের মতো কঠিন ভাষা ব্যবহার না করে, বন্ধুর মতো সহজ ও আকর্ষণীয় বাংলায় মুভির পুরো গল্পটি বলবে।"

    prompt = f"""
    {lang_instruction}
    এই পুরো মুভির ভিডিওটি দেখে এমনভাবে স্ক্রিপ্ট তৈরি করো যেন দর্শক ঠিক সেই দৃশ্যের সাথেই গল্পটি শুনতে পায়।

    গুরুত্বপূর্ণ নিয়মাবলি:
    ১. আউটপুটটি শুধুমাত্র একটি ভ্যালিড JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা বা মার্কডাউন দিবে না।
    ২. মুভির একদম শুরুর টাইটেল বা ক্রেডিট স্ক্রিন এবং একদম শেষের ক্রেডিট স্ক্রিন সম্পূর্ণ বাদ দিবে।
    ৩. প্রথম দৃশ্যের (Scene 1) 'narration' হবে হুবহু: "{intro_line}" এবং এর 'start_time' হবে মুভির মূল গল্প শুরু হওয়ার একদম প্রথম দৃশ্যের সময়।
    ৪. পুরো মুভির শুরু থেকে শেষ পর্যন্ত বিস্তারিত গল্প বলার জন্য মোট ৪৫ থেকে ৫৫টি সিন (Scenes) তৈরি করবে। প্রতিটি 'start_time' ("HH:MM:SS") হবে।
    ৫. প্রতিটি 'narration' অবশ্যই অন্তত ৩ থেকে ৪টি পূর্ণ বাক্যে (প্রায় ৪০ থেকে ৫০ শব্দে) বিস্তারিত বর্ণনা হতে হবে, যাতে প্রতিটি সিন ১৫ থেকে ২০ সেকেন্ড ধরে চলে। খুব ছোট ১ লাইনের বর্ণনা একদমই দিবে না।

    JSON ফরম্যাট উদাহরণ:
    [
      {{"start_time": "00:01:15", "narration": "{intro_line}"}},
      {{"start_time": "00:02:30", "narration": "এখানে দৃশ্যের বিস্তারিত বর্ণনা থাকবে যা অন্তত ৪০-৫০ শব্দের হবে..."}}
    ]
    """

    models_to_try = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.0-flash"]
    response = None

    for attempt in range(9):
        current_model = models_to_try[attempt % len(models_to_try)]
        try:
            print(f"Generating human-like {selected_lang} script using {current_model} (Attempt {attempt+1})...")
            response = client.models.generate_content(
                model=current_model,
                contents=[video_file, prompt]
            )
            break
        except Exception as e:
            print(f"Model busy/unavailable ({e}), switching model in 10 seconds...")
            time.sleep(10)

    if response is None:
        raise RuntimeError("Gemini models are temporarily overloaded. Please try again in 2 minutes.")

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Human-like frame-synced script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
