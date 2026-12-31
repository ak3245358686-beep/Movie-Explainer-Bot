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
        intro_line = "Welcome back to Skash Explains! Today we are going to explain an incredible and thrilling movie in complete detail from start to finish. So without wasting any time, let's dive right into the story!"
        lang_instruction = "তুমি 'Skash Explains' ইউটিউব চ্যানেলের একজন টপ-ক্লাস প্রফেশনাল ইংরেজি মুভি এক্সপ্লেইনার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি দৃশ্য, চরিত্র, সংলাপ, সাসপেন্স এবং ক্লাইম্যাক্স একদম বিস্তারিতভাবে ও গল্পের ছলে ইংরেজিতে সাজিয়ে লেখো যেন দর্শক পুরো মুভিটি দেখার স্বাদ পায়।"
    elif selected_lang == "Hindi":
        intro_line = "स्वागत है आपका Skash Explains चैनल पर! आज हम एक बेहद शानदार और रोमांचक फिल्म की पूरी कहानी शुरुआत से लेकर अंत तक विस्तार से समझने वाले हैं। तो बिना किसी देरी के चलिए कहानी शुरू करते हैं!"
        lang_instruction = "তুমি 'Skash Explains' ইউটিউব চ্যানেলের একজন টপ-ক্লাস প্রফেশনাল হিন্দি মুভি এক্সপ্লেইনার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি দৃশ্য, চরিত্র, সংলাপ, সাসপেন্স এবং ক্লাইম্যাক্স একদম বিস্তারিতভাবে ও গল্পের ছলে হিন্দিতে (देवनागरी) সাজিয়ে লেখো যেন দর্শক পুরো মুভিটি দেখার স্বাদ পায়।"
    else:
        intro_line = "হ্যালো বন্ধুরা, স্বাগতম আপনাদের প্রিয় চ্যানেল Skash Explains-এ! আজ আমরা দারুণ রোমাঞ্চকর একটি মুভির পুরো গল্প শুরু থেকে শেষ পর্যন্ত একদম বিস্তারিতভাবে সহজ বাংলায় জানব। তো চলুন, আর দেরি না করে মূল গল্পে চলে যাওয়া যাক!"
        lang_instruction = "তুমি 'Skash Explains' ইউটিউব চ্যানেলের একজন টপ-ক্লাস প্রফেশনাল বাংলা মুভি এক্সপ্লেইনার। পুরো মুভির শুরু থেকে শেষ পর্যন্ত প্রতিটি দৃশ্য, চরিত্র, সংলাপ, সাসপেন্স এবং ক্লাইম্যাক্স একদম বিস্তারিতভাবে ও গল্পের ছলে সহজ বাংলায় সাজিয়ে লেখো যেন দর্শক পুরো মুভিটি দেখার স্বাদ পায়।"

    prompt = f"""
    {lang_instruction}
    এই পুরো মুভির অডিওটি মন দিয়ে শুনে পুরো মুভির গল্পটি এমনভাবে বিস্তারিত সাজিয়ে লেখো যেন কোনো গুরুত্বপূর্ণ দৃশ্য বা টুইস্ট বাদ না পড়ে।

    নিয়মাবলি:
    ১. আউটপুট অবশ্যই শুধুমাত্র একটি JSON লিস্ট ফরম্যাটে দিবে। অন্য কোনো লেখা দিবে না।
    ২. একদম প্রথম দৃশ্যের (Scene 1) 'narration' অবশ্যই হুবহু এই ইন্ট্রোটি হবে: "{intro_line}" এবং এর 'start_time' হবে "00:00:30"।
    ৩. পুরো মুভির শুরু থেকে শেষ পর্যন্ত কভার করার জন্য মোট ১০০ থেকে ১২০টি দৃশ্য (Scenes) তৈরি করবে। প্রতিটি 'narration' একটু বড় ও বিস্তারিত হবে (যা পড়তে ৮ থেকে ১০ সেকেন্ড সময় লাগবে) এবং 'start_time' হবে মুভির ঠিক ওই দৃশ্যটি শুরু হওয়ার সময় ("HH:MM:SS" ফরম্যাটে)।
    ৪. একদম শেষ দৃশ্যে মুভির সমাপ্তি বুঝিয়ে Skash Explains চ্যানেলটি সাবস্ক্রাইব করার কথা বলে বিদায় নিবে।
    """

    print(f"Generating 12-15 minute professional {selected_lang} script for Skash Explains...")
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[audio_file, prompt]
    )

    raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
    with open("script.json", "w", encoding="utf-8") as f:
        f.write(raw_text)
    print("Professional 12-15 min Skash Explains script generated successfully!")

if __name__ == "__main__":
    generate_movie_script()
