import os
import time
from google import genai

def generate_movie_script():
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    selected_lang = os.environ.get("LANGUAGE", "Bangla")

    print(f"Selected Language: {selected_lang}")
    print("Uploading movie audio to Gemini...")
    audio_file = client.files.upload(file="movie_audio.mp3")

    while audio_file.state.name == "PROCESSING":
        time.sleep(3)
        audio_file = client.files.get(name=audio_file.name)

    if selected_lang == "English":
        lang_instruction = "তুমি একজন জনপ্রিয় ইংরেজি (English) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি গুরুত্বপূর্ণ ঘটনা, টুইস্ট এবং ক্লাইম্যাক্স আকর্ষণীয় ও সহজ ইংরেজি (English) ভাষায় বিস্তারিতভাবে সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই ইংরেজিতে হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "At the very beginning of the story, we see Rahim running desperately through a deep, dark forest as someone is chasing him."}, {"start_time": "00:05:40", "narration": "Suddenly, a mysterious man steps out of the shadows, leaving Rahim completely shocked because everyone thought he died 10 years ago!"}]'
    elif selected_lang == "Hindi":
        lang_instruction = "তুমি একজন জনপ্রিয় হিন্দি (Hindi) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি গুরুত্বপূর্ণ ঘটনা, টুইস্ট এবং ক্লাইম্যাক্স আকর্ষণীয় ও সহজ হিন্দি (Hindi - দেবনাগরী) ভাষায় বিস্তারিতভাবে সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই হিন্দিতে হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "कहानी की शुरुआत में हम देखते हैं कि रहीम एक घने और अंधेरे जंगल के बीच से अपनी जान बचाकर भाग रहा है।"}, {"start_time": "00:05:40", "narration": "अचानक अंधेरे से एक ऐसा रहस्यमयी इंसान बाहर आता है जिसे १० साल पहले मरा हुआ मान लिया गया था!"}]'
    else:
        lang_instruction = "তুমি একজন জনপ্রিয় বাংলা (Bangla) মুভি এক্সপ্লেইনার ইউটিউবার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি গুরুত্বপূর্ণ ঘটনা, টুইস্ট এবং ক্লাইম্যাক্স আকর্ষণীয় ও সহজ বাংলা ভাষায় বিস্তারিতভাবে সাজিয়ে লেখো। প্রতিটি 'narration' অবশ্যই বাংলায় হবে।"
        example_text = '[{"start_time": "00:02:15", "narration": "গল্পের শুরুতেই আমরা দেখতে পাই রহিম এক গভীর ও অন্ধকার জঙ্গলের ভেতর দিয়ে প্রাণপণে দৌড়াচ্ছে, কারণ কেউ একজন তাকে তাড়া করছে।"}, {"start_time": "00:05:40", "narration": "হঠাৎ অন্ধকার থেকে তার সামনে এমন এক রহস্যময় মানুষ এসে দাঁড়ায় যাকে সবাই ১০ বছর আগে মৃত ভেবেছিল!"}]'

    prompt = f"""
    {lang_instruction}
    এই পুরো মুভির অডিওটি শুনে পুরো মুভির গল্পটি শুরু থেকে শেষ পর্যন্ত এমনভাবে বিস্তারিত সাজিয়ে লেখো যেন দর্শক পুরো মুভিটি দেখার স্বাদ পায়।

    নিয়মাবলি:
    ১. আউটপুট অবশ্যই শুধুমাত্র একটি JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা দিবে না।
    ২. প্রতিটি অংশে 'narration' ({selected_lang} ভাষায় বিস্তারিত গল্প বলার স্ক্রিপ্ট, যা পড়তে ৮ থেকে ১০ সেকেন্ড সময় লাগবে) এবং 'start_time' (মুভির ঠিক ওই দৃশ্যটি শুরু হওয়ার সময় "HH:MM:SS" ফরম্যাটে) থাকবে।
    ৩. পুরো মুভি কভার করার জন্য মোট ৬০ থেকে ৭০টি দৃশ্য (Scenes) তৈরি করবে, যাতে ফাইনাল ভিডিওটি ৮ থেকে ১২ মিনিটের হয়।

    উদাহরণ ফরম্যাট:
    {example_text}
    """

    print(f"Generating detailed {selected_lang} script for YouTube...")
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[audio_file, prompt]
    )

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Detailed YouTube script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
