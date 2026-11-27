from fastapi import FastAPI
from pydantic import BaseModel
from ai_ml.serving.chatbot import reply

app = FastAPI(title="Movie Recommender")


class Msg(BaseModel):
    message: str


@app.post("/chat")
def chat(body: Msg):
    text, movies = reply(body.message)
    return {"reply": text, "movies": movies}