# YouTube Content Filter

A web app that analyzes YouTube videos for harmful content using Google Gemini AI. Built for parents to quickly evaluate whether a video is appropriate for children aged 12 and under.

Based on the research paper: *Content Filtering on YouTube: An LLM Approach for Detecting and Scoring Harmful Content* — WWW Companion '25.

---

## How It Works

1. Paste a YouTube URL into the app
2. The app fetches the video's subtitles (via YouTube API → yt-dlp fallback → Whisper transcription)
3. Subtitles are sent to Gemini 2.5 Flash with a role-playing content moderation prompt
4. Scores are generated for 17 harmful content metrics based on BBFC guidelines
5. Results are displayed with a verdict, overall score, sentiment, and per-metric breakdown

---

## Harmful Content Metrics

Scores range from 0.0 (absent) to 1.0 (extreme). Flagged as harmful based on BBFC thresholds:

| Metric | Harmful if |
|---|---|
| Violence, Sexual Scene, Sexual Violence, Monster | High (≥ 0.66) |
| All other 13 metrics | Medium (≥ 0.33) |

Metrics: Violence, Sexual Scene, Sexual Violence, Sexual Threat, Nudity, Drug Reference, Offensive Language, Discriminatory Language, Self Harm, Social Behavior, Threat, Horror, Death, Raunchy, Depression, Addiction, Monster.

---

## Project Structure

```
YTdoc/
├── .env                        ← API keys (not committed)
└── ytfilter/
    ├── manage.py
    ├── requirements.txt
    ├── ytfilter/               ← Django project settings
    │   ├── settings.py
    │   └── urls.py
    └── filter/                 ← Main app
        ├── views.py            ← Orchestrates the full pipeline
        ├── scorer.py           ← Gemini 2.5 Flash scoring logic
        ├── subtitle_fetcher.py ← Subtitle retrieval (3-step fallback)
        ├── prompts.py          ← BBFC metrics + role-playing prompt
        └── templates/filter/
            └── index.html      ← Bootstrap 5 UI
```

---

## Setup

### 1. Prerequisites

- Python 3.10+
- A **Gemini API key** — get one at [aistudio.google.com](https://aistudio.google.com)
- A **YouTube Data API v3 key** — get one at [console.cloud.google.com](https://console.cloud.google.com)

### 2. Configure API Keys

Create a `.env` file in the `YTdoc/` root directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
YOUTUBE_API_KEY=your_youtube_api_key_here
```

### 3. Install Dependencies

```bash
cd ytfilter
pip install -r requirements.txt
```

### 4. Run the Server

```bash
python manage.py runserver
```

Open your browser at **http://127.0.0.1:8000**

---

## Usage

1. Go to `http://127.0.0.1:8000`
2. Paste any YouTube URL (e.g. `https://www.youtube.com/watch?v=dQw4w9WgXcQ`)
3. Click **Analyze**
4. View the verdict, overall harm score, sentiment, and detailed metric bars

---

## Subtitle Fetching Strategy

The app tries three methods in order:

1. **YouTube Data API** — fastest, uses official captions if available
2. **yt-dlp** — fallback for auto-generated subtitles
3. **Faster-Whisper** — last resort, transcribes audio locally (slower)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend & Frontend | Django 5.1 |
| LLM | Google Gemini 2.5 Flash |
| Subtitle fetch | YouTube Data API v3, yt-dlp |
| Transcription | Faster-Whisper (base model) |
| UI | Bootstrap 5 |

---

## Reference

Syed Mahbubul Huq and Basem Suleiman. 2025. *Content Filtering on YouTube: An LLM Approach for Detecting and Scoring Harmful Content.* WWW Companion '25, April 28–May 2, 2025, Sydney, NSW, Australia.  
DOI: [10.1145/3701716.3718388](https://doi.org/10.1145/3701716.3718388)
