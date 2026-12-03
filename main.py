
import os
import json
import subprocess
import sys

# Required packages
subprocess.check_call([
    sys.executable, "-m", "pip", "install",
    "google-api-python-client",
    "google-auth",
    "google-auth-httplib2"
])

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

print("YouTube upload system started...")

# GitHub Secrets
client_data = json.loads(os.environ["YOUTUBE_CLIENT_SECRET_JSON"])
refresh_token = os.environ["YOUTUBE_REFRESH_TOKEN"]

client = client_data["installed"]

credentials = Credentials(
    token=None,
    refresh_token=refresh_token,
    token_uri="https://oauth2.googleapis.com/token",
    client_id=client["client_id"],
    client_secret=client["client_secret"],
    scopes=["https://www.googleapis.com/auth/youtube.upload"]
)

youtube = build("youtube", "v3", credentials=credentials)

video_file = "video.mp4"

if not os.path.exists(video_file):
    print("video.mp4 nahi mila.")
    print("Upload system ready hai; next step video generation hai.")
    sys.exit(0)

request = youtube.videos().insert(
    part="snippet,status",
    body={
        "snippet": {
            "title": "Daily Hindi Shorts",
            "description": "Daily Hindi educational short video.",
            "tags": ["Hindi", "Shorts", "Education"]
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
