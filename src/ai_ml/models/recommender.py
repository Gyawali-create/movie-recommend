import json
import difflib
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

ROOT = Path(__file__).resolve().parents[3]


def _names(text, limit=None):
    items = [d["name"].replace(" ", "") for d in json.loads(text)]
    return items[:limit] if limit else items


def _director(text):
    for d in json.loads(text):
        if d["job"] == "Director":
            return d["name"].replace(" ", "")
    return ""


def load_data(raw_dir=ROOT / "data" / "raw"):
    movies = pd.read_csv(raw_dir / "tmdb_5000_movies.csv")
    credits = pd.read_csv(raw_dir / "tmdb_5000_credits.csv")
    df = movies.merge(credits, left_on="id", right_on="movie_id", suffixes=("", "_c"))
    df["overview"] = df["overview"].fillna("")
    df["soup"] = (
        df["overview"] + " "
        + df["genres"].apply(lambda x: " ".join(_names(x))) + " "
        + df["keywords"].apply(lambda x: " ".join(_names(x))) + " "
        + df["cast"].apply(lambda x: " ".join(_names(x, 3))) + " "
        + df["crew"].apply(_director)
    )
    df["genre_list"] = df["genres"].apply(lambda x: ", ".join(d["name"] for d in json.loads(x)))
    return df[["title", "overview", "genre_list", "vote_average", "soup"]].drop_duplicates("title").reset_index(drop=True)


class Recommender:
    def __init__(self, df):
        self.df = df
        self.tfidf = TfidfVectorizer(stop_words="english", max_features=20000)
        self.matrix = self.tfidf.fit_transform(df["soup"])
        self.titles = df["title"].str.lower().tolist()

    def _top(self, scores, n, skip=None):
        order = scores.argsort()[::-1]
        order = [i for i in order if i != skip][:n]
        return self.df.iloc[order][["title", "genre_list", "vote_average"]].to_dict("records")

    def similar_to(self, title, n=5):
        match = difflib.get_close_matches(title.lower(), self.titles, n=1, cutoff=0.6)
        if not match:
            return None, []
        i = self.titles.index(match[0])
        scores = linear_kernel(self.matrix[i], self.matrix).ravel()
        return self.df.loc[i, "title"], self._top(scores, n, skip=i)

    def from_text(self, text, n=5):
        scores = linear_kernel(self.tfidf.transform([text]), self.matrix).ravel()
        return self._top(scores, n)