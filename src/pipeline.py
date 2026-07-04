"""Assemble sentiment des news et variations de prix, calcule la correlation."""

import os

import pandas as pd

from config import DATA_DIR
from sentiment import score_batch


def load_news() -> pd.DataFrame:
    df = pd.read_csv(os.path.join(DATA_DIR, "news.csv"), parse_dates=["date"])
    scores = score_batch(df["headline"].tolist())
    df["sentiment_score"] = [s["score"] for s in scores]
    df["sentiment_label"] = [s["label"] for s in scores]
    return df


def load_prices() -> pd.DataFrame:
    df = pd.read_csv(os.path.join(DATA_DIR, "prices.csv"), parse_dates=["date"])
    df = df.sort_values(["ticker", "date"])
    df["next_close"] = df.groupby("ticker")["close"].shift(-1)
    df["next_day_return"] = (df["next_close"] - df["close"]) / df["close"]
    return df


def build_dataset() -> pd.DataFrame:
    news = load_news()
    prices = load_prices()
    merged = news.merge(prices[["date", "ticker", "next_day_return"]], on=["date", "ticker"], how="left")
    return merged.dropna(subset=["next_day_return"])


def compute_correlation() -> dict:
    dataset = build_dataset()
    correlation = dataset["sentiment_score"].corr(dataset["next_day_return"])
    return {
        "correlation": None if pd.isna(correlation) else round(float(correlation), 4),
        "n_samples": len(dataset),
        "data": dataset[["date", "ticker", "headline", "sentiment_score", "sentiment_label", "next_day_return"]]
        .assign(date=lambda d: d["date"].dt.strftime("%Y-%m-%d"))
        .to_dict(orient="records"),
    }
