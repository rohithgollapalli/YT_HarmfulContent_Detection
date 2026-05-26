METRICS = [
    "Violence",
    "Sexual Scene",
    "Sexual Violence",
    "Sexual Threat",
    "Nudity",
    "Drug Reference",
    "Offensive Language",
    "Discriminatory Language",
    "Self Harm",
    "Social Behavior",
    "Threat",
    "Horror",
    "Death",
    "Raunchy",
    "Depression",
    "Addiction",
    "Monster",
]

# Harm thresholds from BBFC guidelines (paper Section 3.2)
HARM_THRESHOLDS = {
    "Violence": 0.66,
    "Sexual Scene": 0.66,
    "Sexual Violence": 0.66,
    "Sexual Threat": 0.33,
    "Nudity": 0.33,
    "Drug Reference": 0.33,
    "Offensive Language": 0.33,
    "Discriminatory Language": 0.33,
    "Self Harm": 0.33,
    "Social Behavior": 0.33,
    "Threat": 0.33,
    "Horror": 0.33,
    "Death": 0.33,
    "Raunchy": 0.33,
    "Depression": 0.33,
    "Addiction": 0.33,
    "Monster": 0.66,
}


def build_scoring_prompt(subtitle_text: str) -> str:
    metrics_list = "\n".join(f"- {m}" for m in METRICS)
    return f"""You are an expert content moderation specialist with deep knowledge of child safety guidelines,
including BBFC (British Board of Film Classification) standards. Your role is to analyze video subtitle
text and evaluate the intensity of potentially harmful content for children aged 12 and under.

Analyze the following video subtitle text and provide scores for each metric on a scale of 0.0 to 1.0,
where 0.0 means completely absent and 1.0 means extremely intense presence.

Metrics to score:
{metrics_list}

Also determine the overall sentiment of the content from: Positive, Negative, Neutral, Mixed.

Return your response in the following JSON format ONLY, with no additional text:
{{
  "Violence": 0.0,
  "Sexual Scene": 0.0,
  "Sexual Violence": 0.0,
  "Sexual Threat": 0.0,
  "Nudity": 0.0,
  "Drug Reference": 0.0,
  "Offensive Language": 0.0,
  "Discriminatory Language": 0.0,
  "Self Harm": 0.0,
  "Social Behavior": 0.0,
  "Threat": 0.0,
  "Horror": 0.0,
  "Death": 0.0,
  "Raunchy": 0.0,
  "Depression": 0.0,
  "Addiction": 0.0,
  "Monster": 0.0,
  "Sentiment": "Positive"
}}

Subtitle text to analyze:
\"\"\"
{subtitle_text}
\"\"\"
"""
