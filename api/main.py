from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.ai_ml.serving.recommend import get_recommendations

app = FastAPI(title="Movie Recommender API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RecommendRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500,
                       description="A movie title ('movies like Inception') or a description ('funny space adventure')")


class Movie(BaseModel):
    title: str
    genre_list: str
    vote_average: float


class RecommendResponse(BaseModel):
    message: str
    movies: list[Movie] = []



@app.post("/recommend", response_model=RecommendResponse)
def recommend(body: RecommendRequest):
    """Get movie recommendations from a title or a text description."""
    query = body.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail="Query cannot be empty")
    try:
        text, movies = get_recommendations(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendation failed: {e}")
    return RecommendResponse(message=text, movies=movies)