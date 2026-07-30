import json
from pathlib import Path


DATA_FILE = Path(__file__).parent / "topics.json"


def load_topics() -> dict:
    """Read and return all presentation topics from the JSON file."""
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise FileNotFoundError("The topics.json file could not be found.")
    except json.JSONDecodeError:
        raise ValueError("The topics.json file contains invalid JSON.")


TOPIC_ALIASES = {
    "forest tree": "random forest",
    "forest trees": "random forest",
    "random forests": "random forest",
    "rf": "random forest",

    "decision tree": "decision trees",
    "dt": "decision trees",

    "linear model": "linear regression",
    "logistic model": "logistic regression",

    "neural network": "neural networks",
    "nn": "neural networks",

    "convolutional neural network": "cnn",
    "convolutional neural networks": "cnn",

    "recurrent neural network": "rnn",
    "recurrent neural networks": "rnn",

    "long short term memory": "lstm",
    "long short-term memory": "lstm",

    "transformer": "transformers",
    "embedding": "embeddings",
}


def normalize_topic(topic: str) -> str:
    normalized = topic.lower().strip()

    if normalized in TOPIC_ALIASES:
        return TOPIC_ALIASES[normalized]

    topics = load_topics()

    for stored_topic in topics:
        if stored_topic in normalized or normalized in stored_topic:
            return stored_topic

    return normalized


def get_topic_notes(topic: str) -> dict:
    """Retrieve the explanation and key points for a topic."""
    topics = load_topics()
    topic_key = normalize_topic(topic)

    if topic_key not in topics:
        return {
            "success": False,
            "message": f"No notes were found for '{topic}'.",
            "available_topics": [
                topic_data["title"] for topic_data in topics.values()
            ],
        }

    topic_data = topics[topic_key]

    return {
    "success": True,
    "title": topic_data["title"],
    "explanation": topic_data["explanation"],
    "example": topic_data["example"],
    "key_points": topic_data["key_points"],
}


def generate_outline(topic: str, duration: int = 5) -> dict:
    """Generate a presentation outline using the topic notes."""
    topic_data = get_topic_notes(topic)

    if not topic_data["success"]:
        return topic_data

    key_points = topic_data["key_points"]
    topic_title = topic_data["title"]

    outline = [
        "Introduction",
        f"What is {topic_title}?",
    ]

    if duration <= 3:
        outline.append(key_points[0])

    elif duration <= 7:
        outline.extend(key_points[:3])

    else:
        outline.extend(key_points)

    outline.append("Conclusion")

    return {
        "success": True,
        "topic": topic_title,
        "duration": duration,
        "outline": outline,
    }


def generate_practice_questions(
    topic: str,
    difficulty: str = "medium",
) -> dict:
    """Return practice questions based on the selected difficulty."""
    topics = load_topics()
    topic_key = normalize_topic(topic)

    if topic_key not in topics:
        return {
            "success": False,
            "message": f"No topic named '{topic}' was found.",
        }

    questions = topics[topic_key]["practice_questions"]
    difficulty = difficulty.lower().strip()

    if difficulty not in questions:
        difficulty = "medium"

    return {
        "success": True,
        "topic": topics[topic_key]["title"],
        "difficulty": difficulty,
        "questions": questions[difficulty],
    }