import re
from src.ai_ml.models.recommender import Recommender, load_data

rec = Recommender(load_data())


def get_recommendations(message: str):
    msg = message.strip()
    m = re.search(r"(?:(?:movies?|films?)\s+like|similar\s+to|similar)\s+(.+)", msg, re.I)
    if m:
        title, movies = rec.similar_to(m.group(1).strip(" ?.!"))
        if not movies:
            return "I couldn't find that movie. Try another title?", []
        return f"If you liked **{title}**, try these:", movies
    return "Here are movies that match what you described:", rec.from_text(msg)