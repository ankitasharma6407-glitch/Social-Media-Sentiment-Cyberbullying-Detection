import os
import re
import requests

API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_video_id(url):
    patterns = [
        r"v=([a-zA-Z0-9_-]+)",
        r"youtu\.be/([a-zA-Z0-9_-]+)",
        r"shorts/([a-zA-Z0-9_-]+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def fetch_youtube_comments(video_url):
    if not API_KEY:
        return ["YouTube API key is missing. Please set YOUTUBE_API_KEY."]

    video_id = get_video_id(video_url)

    if not video_id:
        return ["Invalid YouTube URL"]

    comments = []
    next_page_token = None
    max_pages = 50

    try:
        for _ in range(max_pages):
            url = (
                "https://www.googleapis.com/youtube/v3/commentThreads"
                f"?part=snippet&videoId={video_id}&key={API_KEY}"
                "&maxResults=100&textFormat=plainText"
            )

            if next_page_token:
                url += f"&pageToken={next_page_token}"

            response = requests.get(url, timeout=20)

            if response.status_code != 200:
                return [f"API Error: {response.status_code}"] if not comments else comments

            data = response.json()

            for item in data.get("items", []):
                raw_comment = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                comment = re.sub(r"<.*?>", "", raw_comment).strip()[:200]
                comments.append(comment)

            next_page_token = data.get("nextPageToken")
            if not next_page_token:
                break

        if not comments:
            return ["No comments found, comments may be disabled or restricted by YouTube API"]

        return comments

    except Exception as e:
        return [f"Error: {str(e)}"] if not comments else comments