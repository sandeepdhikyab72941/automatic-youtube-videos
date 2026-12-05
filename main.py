
import os
import sys
import json
import subprocess
import datetime
import urllib.request

subprocess.check_call([
    sys.executable, "-m", "pip", "install",
    "google-api-python-client",
    "google-auth",
    "google-auth-httplib2",
    "gTTS",
    "moviepy==1.0.3",
    "Pillow"
])

subprocess.run(
    ["apt-get", "update", "-qq"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)
subprocess.run(
    ["apt-get", "install", "-y", "-qq", "fonts-noto-core"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)

from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

facts = [
    ("क्या आप जानते हैं?", "ऑक्टोपस के तीन दिल होते हैं। इसके दो दिल गलफड़ों तक खून पहुंचाते हैं और एक पूरे शरीर में।"),
    ("रोचक जानकारी", "सूरज की रोशनी को पृथ्वी तक पहुंचने में लगभग 8 मिनट 20 सेकंड लगते हैं।"),
    ("दिमाग तेज करो", "शहद सही तरीके से रखा जाए तो बहुत लंबे समय तक खराब नहीं होता।"),
    ("अनोखा तथ्य", "जिराफ की जीभ लगभग 45 से 50 सेंटीमीटर लंबी हो सकती है।"),
    ("क्या आप जानते हैं?", "चंद्रमा हर साल पृथ्वी से लगभग 3.8 सेंटीमीटर दूर जा रहा है।"),
    ("रोचक जानकारी", "मानव शरीर में एक वयस्क के आमतौर पर 206 हड्डियां होती हैं।"),
    ("अनोखा तथ्य", "डॉल्फिन एक आंख खुली रखकर भी सो सकती हैं।"),
    ("दिमाग तेज करो", "पृथ्वी का लगभग 71 प्रतिशत हिस्सा पानी से ढका हुआ है।"),
    ("क्या आप जानते हैं?", "चींटियां अपने वजन से कई गुना ज्यादा भार उठा सकती हैं।"),
    ("रोचक जानकारी", "बृहस्पति हमारे सौरमंडल का सबसे बड़ा ग्रह है।"),
    ("अनोखा तथ्य", "तितलियां अपने पैरों से स्वाद महसूस कर सकती हैं।"),
    ("क्या आप जानते हैं?", "मानव हृदय एक दिन में लगभग एक लाख बार धड़कता है।"),
    ("रोचक जानकारी", "बांस की कुछ प्रजातियां एक दिन में लगभग 90 सेंटीमीटर तक बढ़ सकती हैं।"),
    ("अनोखा तथ्य", "शार्क की कुछ प्रजातियां बहुत लंबे समय तक जीवित रह सकती हैं।"),
    ("दिमाग तेज करो", "इंद्रधनुष में सात मुख्य रंग दिखाई देते हैं।"),
    ("क्या आप जानते हैं?", "अंटार्कटिका पृथ्वी का सबसे ठंडा महाद्वीप है।"),
    ("रोचक जानकारी", "पेड़ प्रकाश संश्लेषण की प्रक्रिया से अपना भोजन बनाते हैं।"),
    ("अनोखा तथ्य", "कोआला के फिंगरप्रिंट इंसानों से काफी मिलते-जुलते हैं।"),
    ("क्या आप जानते हैं?", "शनि ग्रह के चारों ओर सुंदर छल्ले हैं।"),
    ("रोचक जानकारी", "पृथ्वी सूर्य का एक चक्कर लगभग 365 दिन में पूरा करती है।")
]

today = datetime.date.today()
title, fact = facts[today.toordinal() % len(facts)]

script = (
    "नमस्कार दोस्तों! स्वागत है चुटु ज्ञान वर्ल्ड में। "
    + title + " "
    + fact
    + " ऐसी ही मजेदार जानकारी के लिए चैनल को सब्सक्राइब करें। धन्यवाद!"
)

print("आज की वीडियो तैयार हो रही है:", title)

audio_file = "voice.mp3"
video_file = "video.mp4"
font_file = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"

tts = gTTS(text=script, lang="hi", slow=False)
tts.save(audio_file)

font = ImageFont.truetype(font_file, 48)
small_font = ImageFont.truetype(font_file, 34)

def make_card(heading, message, number):
    img = Image.new("RGB", (720, 1280), (15, 28, 65))
    draw = ImageDraw.Draw(img)

    for y in range(1280):
        color = (
            15 + int(y / 30),
            28 + int(y / 25),
            65 + int(y / 20)
        )
        draw.line((0, y, 720, y), fill=color)

    draw.rounded_rectangle(
        (35, 150, 685, 1130),
        radius=35,
        fill=(25, 48, 95),
        outline=(255, 210, 70),
        width=5
    )

    draw.text(
        (360, 260),
        "CHOTU GYAAN WORLD",
        font=small_font,
        fill="yellow",
        anchor="mm"
    )

    draw.text(
        (360, 430),
        heading,
        font=font,
        fill="white",
        anchor="mm"
    )

    words = message.split()
    lines = []
    line = ""

    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] < 570:
            line = test
        else:
            if line:
                lines.append(line)
            line = word

    if line:
        lines.append(line)

    y = 570
    for line in lines:
        draw.text(
            (360, y),
            line,
            font=font,
            fill="white",
            anchor="mm"
        )
        y += 85

    draw.text(
        (360, 1000),
        "LIKE  |  SHARE  |  SUBSCRIBE",
        font=small_font,
        fill="yellow",
        anchor="mm"
    )

    path = f"slide_{number}.jpg"
    img.save(path, quality=90)
    return path

cards = [
    make_card("नमस्कार दोस्तों!", "आज जानिए एक मजेदार और अनोखा तथ्य।", 1),
    make_card(title, fact, 2),
    make_card("याद रखिए!", "हर दिन कुछ नया सीखना बहुत जरूरी है।", 3),
    make_card("चुटु ज्ञान", "ऐसी जानकारी आपको कैसी लगी?", 4),
    make_card("धन्यवाद!", "और वीडियो के लिए चैनल सब्सक्राइब करें।", 5)
]

audio = AudioFileClip(audio_file)
duration = audio.duration / len(cards)

clips = [
    ImageClip(path).set_duration(duration)
    for path in cards
]

final_video = concatenate_videoclips(clips)
final_video = final_video.set_audio(audio)

final_video.write_videofile(
    video_file,
    fps=24,
    codec="libx264",
    audio_codec="aac",
    preset="ultrafast"
)

audio.close()
final_video.close()

client_data = json.loads(
    os.environ["YOUTUBE_CLIENT_SECRET_JSON"]
)

client = client_data["web"]
refresh_token = os.environ["YOUTUBE_REFRESH_TOKEN"]

credentials = Credentials(
    token=None,
    refresh_token=refresh_token,
    token_uri="https://oauth2.googleapis.com/token",
    client_id=client["client_id"],
    client_secret=client["client_secret"],
    scopes=["https://www.googleapis.com/auth/youtube.upload"]
)

youtube = build("youtube", "v3", credentials=credentials)

request = youtube.videos().insert(
    part="snippet,status",
    body={
        "snippet": {
            "title": "आज का रोचक ज्ञान | Chotu Gyaan World",
            "description": script + "\n#HindiFacts #ChotuGyaan #Shorts",
            "tags": ["Hindi", "Facts", "Knowledge", "Shorts"]
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": True
        }
    },
    media_body=MediaFileUpload(
        video_file,
        mimetype="video/mp4",
        resumable=True
    )
)

response = request.execute()

print("YouTube upload successful!")
print("Video ID:", response["id"])
