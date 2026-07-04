"""API REST exposant le scoring de sentiment et la correlation sentiment/prix."""

from fastapi import FastAPI
from pydantic import BaseModel

from pipeline import compute_correlation
from sentiment import score_batch, score_text

app = FastAPI(title="Market Sentiment Scoring Pipeline")


class TextIn(BaseModel):
    text: str


class BatchIn(BaseModel):
    texts: list[str]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/score")
def score(payload: TextIn):
    return score_text(payload.text)


@app.post("/score-batch")
def score_many(payload: BatchIn):
    return score_batch(payload.texts)


@app.get("/correlation")
def correlation():
    return compute_correlation()
