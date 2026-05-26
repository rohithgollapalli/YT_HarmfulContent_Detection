import os
import re
import tempfile
import xml.etree.ElementTree as ET
from urllib.parse import urlparse, parse_qs

from googleapiclient.discovery import build


def extract_video_id(url: str) -> str:
    parsed = urlparse(url)
    if parsed.hostname in ("youtu.be",):
        return parsed.path.lstrip("/")
    if parsed.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        qs = parse_qs(parsed.query)
        if "v" in qs:
            return qs["v"][0]
    raise ValueError(f"Could not extract video ID from URL: {url}")


def get_video_metadata(video_id: str, api_key: str) -> dict:
    youtube = build("youtube", "v3", developerKey=api_key)
    response = (
        youtube.videos()
        .list(part="snippet,contentDetails", id=video_id)
        .execute()
    )
    items = response.get("items", [])
    if not items:
        raise ValueError("Video not found or unavailable.")
    item = items[0]
    return {
        "title": item["snippet"]["title"],
        "channel": item["snippet"]["channelTitle"],
        "thumbnail": item["snippet"]["thumbnails"].get("high", {}).get("url", ""),
        "age_restricted": item["contentDetails"]
            .get("contentRating", {})
            .get("ytRating") == "ytAgeRestricted",
    }


def _parse_xml_captions(xml_text: str) -> str:
    try:
        root = ET.fromstring(xml_text)
        texts = [elem.text.strip() for elem in root.iter() if elem.text]
        return " ".join(t for t in texts if t)
    except ET.ParseError:
        return xml_text


def fetch_subtitles_via_api(video_id: str, api_key: str) -> str | None:
    youtube = build("youtube", "v3", developerKey=api_key)
    try:
        response = youtube.captions().list(part="snippet", videoId=video_id).execute()
        captions = response.get("items", [])
        if not captions:
            return None
        caption_id = next(
            (c["id"] for c in captions if c["snippet"]["language"].startswith("en")),
            captions[0]["id"],
        )
        raw = youtube.captions().download(id=caption_id, tfmt="ttml").execute()
        return _parse_xml_captions(raw.decode("utf-8"))
    except Exception:
        return None


def fetch_subtitles_via_ytdlp(video_id: str) -> str | None:
    try:
        import yt_dlp

        url = f"https://www.youtube.com/watch?v={video_id}"
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts = {
                "writesubtitles": True,
                "writeautomaticsub": True,
                "subtitleslangs": ["en"],
                "subtitlesformat": "vtt",
                "skip_download": True,
                "outtmpl": os.path.join(tmpdir, "%(id)s.%(ext)s"),
                "quiet": True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            for fname in os.listdir(tmpdir):
                if fname.endswith(".vtt"):
                    with open(os.path.join(tmpdir, fname), "r", encoding="utf-8") as f:
                        raw = f.read()
                    raw = re.sub(r"WEBVTT.*?\n\n", "", raw, flags=re.DOTALL)
                    raw = re.sub(r"\d{2}:\d{2}:\d{2}\.\d{3} --> .*\n", "", raw)
                    raw = re.sub(r"<[^>]+>", "", raw)
                    lines = [l.strip() for l in raw.splitlines() if l.strip()]
                    deduped = [lines[0]] if lines else []
                    for line in lines[1:]:
                        if line != deduped[-1]:
                            deduped.append(line)
                    return " ".join(deduped)
    except Exception:
        return None
    return None


def transcribe_with_whisper(video_id: str) -> str | None:
    try:
        import yt_dlp
        from faster_whisper import WhisperModel

        url = f"https://www.youtube.com/watch?v={video_id}"
        with tempfile.TemporaryDirectory() as tmpdir:
            audio_path = os.path.join(tmpdir, "audio.mp3")
            ydl_opts = {
                "format": "bestaudio/best",
                "outtmpl": audio_path,
                "quiet": True,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            model = WhisperModel("base", device="cpu", compute_type="int8")
            segments, _ = model.transcribe(audio_path, beam_size=5)
            return " ".join(seg.text for seg in segments)
    except Exception:
        return None


def get_subtitles(video_id: str, api_key: str) -> tuple[str | None, str]:
    text = fetch_subtitles_via_api(video_id, api_key)
    if text and len(text.strip()) > 50:
        return text, "YouTube API"

    text = fetch_subtitles_via_ytdlp(video_id)
    if text and len(text.strip()) > 50:
        return text, "yt-dlp"

    text = transcribe_with_whisper(video_id)
    if text and len(text.strip()) > 50:
        return text, "Whisper (transcribed)"

    return None, "none"
