import json
import os
import random
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
DATABASE_FILE = ROOT / "quizbowl_topics.json"

CATEGORY_ALIASES = {
    "art": "art",
    "lit": "literature",
    "literature": "literature",
    "mil": "military",
    "military": "military",
    "music": "music",
    "mus": "music",
    "people": "people",
    "pop": "people",
}


def load_database(path: Path = DATABASE_FILE) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError("Run `python normalize_database.py` to create quizbowl_topics.json first.")
    return json.loads(path.read_text())


def load_topics(category: str | None = None) -> list[dict[str, Any]]:
    records = load_database()["records"]
    if category is None:
        return records

    normalized_category = CATEGORY_ALIASES.get(category.lower(), category.lower())
    return [record for record in records if record["category"] == normalized_category]


def topic_chooser(category: str | None = None) -> dict[str, Any]:
    topics = load_topics(category)
    if not topics:
        raise ValueError(f"No topics found for category: {category}")

    weights = [max(1, record.get("frequency") or 1) for record in topics]
    return random.choices(topics, weights=weights, k=1)[0]


def topic_context(record: dict[str, Any]) -> list[str]:
    fields = ("type", "creator", "date", "significance", "category")
    return [f"{field}: {record[field]}" for field in fields if record.get(field)]


def chatfunc(
    topic: str | None = None,
    additional_info: list[str] | None = None,
    record: dict[str, Any] | None = None,
) -> str:
    from google import genai

    if record is None and topic is None:
        record = topic_chooser()

    if record is not None:
        topic = record["title"]
        additional_info = topic_context(record)

    info_string = "\n".join(additional_info or [])
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        api_key_file = ROOT / "api_key.txt"
        if api_key_file.exists():
            api_key = api_key_file.read_text().strip()
    if not api_key:
        raise EnvironmentError("Set GOOGLE_API_KEY or create api_key.txt before calling Gemini.")

    client = genai.Client(api_key=api_key)
    model_name = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash-lite")

    prompt = f"""
Please generate one pyramidal quizbowl tossup question for this topic:

Topic: {topic}
Context:
{info_string}

Requirements:
- Begin with lesser-known clues and gradually move toward easier clues.
- Use a stem such as "This..." or "These..." where natural.
- Include exactly one [[power]] marker when the tossup has a legitimate early, difficult scoring point.
- Place [[power]] after a hard but answerable clue, before the giveaway clues and before "For 10 points,".
- If the topic truly cannot support a fair power mark, omit [[power]] rather than placing it arbitrarily.
- End the clue text with "For 10 points," followed by the most revealing clue.
- Keep the question between 45 and 120 words.
- Add a [[citation]] section listing reputable sources used.
- Add a [[answer]] section with the intended answer and acceptable alternates.
"""
    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text


if __name__ == "__main__":
    item = topic_chooser("art")
    print(chatfunc(record=item))