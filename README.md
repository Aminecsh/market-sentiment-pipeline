# Pipeline de Scoring de Sentiment de Marché

Agent qui lit des news financières, leur attribue un score de sentiment
(-1 à +1) via Claude, puis mesure la corrélation entre ce sentiment et la
variation de prix du jour suivant. Le tout exposé via une API REST FastAPI.

## Comment ça marche (résumé)

```
data/news.csv (date, ticker, titre)         data/prices.csv (date, ticker, close)
        │                                            │
        ▼                                            ▼
1. Chaque titre est envoyé à Claude          2. Calcul du rendement du
   → score -1..+1 + label                       jour suivant (J+1 vs J)
        │                                            │
        └───────────────────┬────────────────────────┘
                             ▼
              3. Jointure sur (date, ticker)
                             ▼
         4. Corrélation de Pearson (sentiment ↔ rendement J+1)
                             ▼
                  5. Exposé via API FastAPI
```

## Pourquoi ces choix

- **Score borné [-1, 1] avec label** : facile à agréger, à visualiser, et à
  comparer statistiquement à un rendement (qui est aussi un nombre continu
  signé).
- **Rendement du jour suivant (J+1)**, pas du jour même : une news publiée
  le jour J a le temps d'être digérée par le marché le jour suivant ; corréler
  avec le rendement du même jour capterait surtout des news déjà publiées
  avant l'ouverture, ce qui est moins réaliste comme signal exploitable.
- **Claude appelé un titre à la fois** (`score_batch` boucle sur
  `score_text`) plutôt qu'un unique gros prompt avec toutes les news : plus
  simple, plus robuste (une erreur de parsing JSON ne casse qu'une ligne), et
  suffisant pour un flux de news qui n'est pas massivement volumineux.
- **FastAPI** : trois routes suffisent (`/score`, `/score-batch`,
  `/correlation`), pas de couche supplémentaire (pas de base de données,
  pas de queue) — le CSV fait office de source de données pour cette V1.
- **Corrélation de Pearson simple** plutôt qu'un modèle prédictif : c'est la
  mesure la plus directe pour répondre à la question "le sentiment que Claude
  détecte est-il lié aux mouvements de prix ?" avant d'investir dans quelque
  chose de plus complexe (régression, backtesting).

## Installation

```bash
cd market-sentiment-pipeline
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env         # renseigner ANTHROPIC_API_KEY
```

## Utilisation

Lancer l'API :

```bash
uvicorn src.api:app --reload --app-dir src
```

- `POST /score` `{"text": "ACME beats earnings expectations"}`
  → `{"score": 0.8, "label": "positif"}`
- `POST /score-batch` `{"texts": ["...", "..."]}`
  → liste de scores
- `GET /correlation`
  → score de chaque news du fichier `data/news.csv`, rendement associé du
    jour suivant, et coefficient de corrélation global

## Limites connues / pistes d'amélioration

- Le jeu de données fourni (`data/news.csv`, `data/prices.csv`) est un
  exemple factice à 5 lignes : une corrélation calculée sur si peu de points
  n'a aucune valeur statistique, il faut brancher un vrai flux de news
  (API financière) et un historique de prix réel pour un résultat exploitable.
- Pas de cache : chaque appel à `/correlation` rescore toutes les news à
  chaque fois. Pour un vrai flux, stocker les scores déjà calculés (base de
  données) plutôt que rappeler Claude à chaque requête.
- Corrélation globale unique, pas de découpage par ticker ni de test de
  significativité (p-value) : à ajouter si le volume de données le justifie.
