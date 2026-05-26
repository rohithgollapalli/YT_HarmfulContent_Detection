from django.conf import settings
from django.shortcuts import render

from .subtitle_fetcher import extract_video_id, get_video_metadata, get_subtitles
from .scorer import configure_gemini, score_content

configure_gemini(settings.GEMINI_API_KEY)


def index(request):
    context = {}

    if request.method == "POST":
        url = request.POST.get("url", "").strip()
        context["url"] = url

        try:
            video_id = extract_video_id(url)
        except ValueError as e:
            context["error"] = str(e)
            return render(request, "filter/index.html", context)

        try:
            metadata = get_video_metadata(video_id, settings.YOUTUBE_API_KEY)
        except ValueError as e:
            context["error"] = str(e)
            return render(request, "filter/index.html", context)
        except Exception:
            context["error"] = "Could not reach YouTube API. Check your API key."
            return render(request, "filter/index.html", context)

        subtitles, source = get_subtitles(video_id, settings.YOUTUBE_API_KEY)
        if not subtitles:
            context["error"] = "Could not retrieve subtitles or transcribe audio for this video."
            return render(request, "filter/index.html", context)

        try:
            result = score_content(subtitles)
        except Exception as e:
            context["error"] = f"Gemini scoring failed: {e}"
            return render(request, "filter/index.html", context)

        context.update({
            "metadata": metadata,
            "subtitle_source": source,
            "result": result,
            "metrics": result["metrics"].items(),
        })

    return render(request, "filter/index.html", context)
