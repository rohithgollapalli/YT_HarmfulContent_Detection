import json
import re

import google.generativeai as genai

from .prompts import METRICS, HARM_THRESHOLDS, build_scoring_prompt


def configure_gemini(api_key: str):
    genai.configure(api_key=api_key)


def score_content(subtitle_text: str) -> dict:
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        generation_config=genai.GenerationConfig(
            temperature=0.5,
            response_mime_type="application/json",
        ),
    )

    words = subtitle_text.split()
    if len(words) > 8000:
        subtitle_text = " ".join(words[:8000]) + " [truncated]"

    prompt = build_scoring_prompt(subtitle_text)
    response = model.generate_content(prompt)

    raw = response.text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    scores = json.loads(raw)
    return _enrich_scores(scores)


def _enrich_scores(scores: dict) -> dict:
    enriched = {}
    harmful_metrics = []
    total_score = 0.0

    for metric in METRICS:
        value = float(scores.get(metric, 0.0))
        threshold = HARM_THRESHOLDS[metric]

        if value < 0.33:
            intensity = "low"
        elif value < 0.66:
            intensity = "medium"
        else:
            intensity = "high"

        enriched[metric] = {
            "score": round(value, 3),
            "intensity": intensity,
            "harmful": value >= threshold,
            "percent": round(value * 100),
        }
        if value >= threshold:
            harmful_metrics.append(metric)
        total_score += value

    return {
        "metrics": enriched,
        "harmful_metrics": harmful_metrics,
        "overall_score": round(total_score / len(METRICS), 3),
        "overall_percent": round((total_score / len(METRICS)) * 100),
        "is_harmful": len(harmful_metrics) > 0,
        "sentiment": scores.get("Sentiment", "Unknown"),
    }
