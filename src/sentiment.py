"""Scoring de sentiment d'un texte financier via Claude (-1 = tres negatif, +1 = tres positif)."""

import json
import re

from langchain_anthropic import ChatAnthropic

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL

SYSTEM_PROMPT = (
    "Tu es un analyste de marche. Pour le texte financier fourni, renvoie "
    "UNIQUEMENT un objet JSON de la forme "
    '{"score": <float entre -1 et 1>, "label": "positif|neutre|negatif"} '
    "sans aucun texte autour. -1 = tres negatif pour l'entreprise concernee, "
    "+1 = tres positif, 0 = neutre."
)

_llm = ChatAnthropic(model=CLAUDE_MODEL, api_key=ANTHROPIC_API_KEY, temperature=0)


def score_text(text: str) -> dict:
    response = _llm.invoke([
        ("system", SYSTEM_PROMPT),
        ("human", text),
    ])
    content = response.content
    match = re.search(r"\{.*\}", content, re.DOTALL)
    if not match:
        raise ValueError(f"Reponse Claude inattendue: {content}")
    data = json.loads(match.group())
    return {"score": float(data["score"]), "label": data["label"]}


def score_batch(texts: list[str]) -> list[dict]:
    return [score_text(t) for t in texts]
