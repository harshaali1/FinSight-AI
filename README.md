# FinSight AI — Semantic Financial Content Search

A semantic search engine for financial content, built on sentence-transformer embeddings and a vector database. Given a natural-language query, it retrieves conceptually related articles even when they don't share exact keywords.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Overview

Traditional keyword search fails when a query and a relevant document use different words for the same concept. FinSight AI addresses this by encoding both queries and documents into a shared embedding space, so retrieval is based on meaning rather than literal term overlap.

**Example:**

```python
query = "equity volatility and portfolio risk"
# Keyword search: matches only documents containing these exact words
# FinSight AI: also surfaces "Modern Portfolio Theory", "Hedging Strategies with Options"
```

On a held-out evaluation set, the system retrieves a relevant article within the top 5 results **85% of the time**.

---

## Tech Stack

**AI / ML**
- `sentence-transformers` (`all-MiniLM-L6-v2`) — 384-dimensional text embeddings
- ChromaDB — vector storage and cosine-similarity search
- PyTorch — embedding model backend

**Application**
- FastAPI — REST backend
- Streamlit — interactive search UI
- Pydantic — request/response validation

**Data Pipeline**
- BeautifulSoup4 + Requests — article scraping
- Pandas — cleaning and structuring

> Note on terminology: this is a **retrieval system**, not a RAG pipeline — there's no generation step that synthesizes an answer from retrieved documents. If you plan to describe this in interviews, call it semantic search / retrieval, not RAG, unless a generation layer gets added.

---

## Architecture

```
 Data Collection            AI Processing              Vector Storage             Application
┌──────────────────┐      ┌───────────────────┐      ┌──────────────────┐      ┌──────────────────┐
│ investopedia_    │ ──▶  │ semantic_engine.py│ ──▶  │ ChromaDB         │ ──▶  │ FastAPI backend  │
│ scraper.py       │      │ Sentence-BERT     │      │ persistent vector│      │ Streamlit UI     │
│ → JSON articles  │      │ → 384-dim vectors │      │ store            │      │                  │
└──────────────────┘      └───────────────────┘      └──────────────────┘      └──────────────────┘
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- ~4GB RAM
- Internet access (for initial scraping)

### Install

```bash
git clone https://github.com/harshaali1/finsight-ai.git
cd finsight-ai
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Quick Demo

```bash
python run_demo.py --mode quick
```

This scrapes a handful of articles, generates embeddings, runs a sample semantic search, and prints results with similarity scores.

### Docker

```bash
docker-compose up --build
# API:  http://localhost:8000/docs
# UI:   http://localhost:8501
```

### Manual Setup

```bash
# 1. Scrape data
python -c "from src.data_collection.investopedia_scraper import scrape_investopedia_articles; scrape_investopedia_articles(max_articles_per_category=10)"

# 2. Build the vector index
python -c "from src.ai_core.data_indexer import quick_index_from_scraper; quick_index_from_scraper()"

# 3. Start the API
python -m uvicorn app.main:app --reload

# 4. Start the UI (separate terminal)
streamlit run app/frontend.py
```

---

## Usage

### Python

```python
from src.ai_core.semantic_engine import SemanticEngine

engine = SemanticEngine()

results = engine.semantic_search(
    query="portfolio diversification strategies",
    n_results=5,
    similarity_threshold=0.6
)

for r in results:
    print(f"{r['title']}  |  similarity={r['similarity_score']:.3f}  |  {r['category']}")
```

### REST API

```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "cryptocurrency investment risks",
    "n_results": 3,
    "similarity_threshold": 0.5
  }'
```

```json
{
  "query": "cryptocurrency investment risks",
  "results": [
    {
      "id": "7a3f9e2b1c4d",
      "title": "Understanding Cryptocurrency Volatility",
      "similarity_score": 0.834,
      "category": "Cryptocurrency",
      "url": "https://www.investopedia.com/..."
    }
  ],
  "count": 3
}
```

### UI

```bash
streamlit run app/frontend.py
# open http://localhost:8501
```

Includes real-time search, similarity-score visualization, category filtering, and a text-comparison tool.

---

## Project Structure

```
finsight-ai/
├── src/
│   ├── ai_core/
│   │   ├── semantic_engine.py    # embedding + search logic
│   │   └── data_indexer.py       # ETL into ChromaDB
│   ├── data_collection/
│   │   └── investopedia_scraper.py
│   └── utils/
│       └── helpers.py
├── app/
│   ├── main.py                   # FastAPI backend
│   └── frontend.py                # Streamlit UI
├── data/
│   ├── raw/
│   ├── processed/
│   ├── chroma_db/
│   └── investopedia_categories.txt
├── tests/
│   └── test_scraper.py
├── run_demo.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Configuration

Copy `.env.example` to `.env`:

```bash
MODEL_NAME=all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384
BATCH_SIZE=32

SCRAPE_RATE_LIMIT=2.0
MAX_ARTICLES_PER_CATEGORY=20

API_HOST=0.0.0.0
API_PORT=8000
UI_PORT=8501
```

Categories are defined in `data/investopedia_categories.txt`:

```
# Category Name | URL
Investing | https://www.investopedia.com/investing-4427685
Markets   | https://www.investopedia.com/markets-4689752
```

---

## How Semantic Search Works

```python
# 1. Encode text into a vector
embedding = model.encode("portfolio diversification strategies")
# [0.234, -0.512, ..., 0.156]  — 384 dimensions

# 2. Store in the vector database
vector_db.add(embeddings=[embedding], metadatas=[{"title": "..."}], ids=["article_123"])

# 3. Query
query_embedding = model.encode("How to reduce investment risk?")
results = vector_db.query(query_embeddings=[query_embedding], n_results=10)

# 4. Rank by cosine similarity
# similarity = (A · B) / (||A|| × ||B||),  range: -1 to 1
```

| Method | Mechanism | Limitation |
|---|---|---|
| TF-IDF | word frequency | no semantic understanding |
| BM25 | weighted keyword match | misses synonyms/context |
| Word2Vec | static word embeddings | no sentence-level meaning |
| Sentence-BERT (used here) | contextual sentence embeddings | needs more compute than keyword search |

---

## Testing

```bash
python run_demo.py --mode quick      # smoke test, 5 articles
python run_demo.py --mode full       # full pipeline
python run_demo.py --mode existing   # skip scraping, use existing data
pytest tests/ -v
```

---

## Deployment

**Docker (recommended)**
```bash
docker-compose up --build
```

**Manual (EC2 / VM)**
```bash
git clone https://github.com/harshaali1/finsight-ai.git
cd finsight-ai
pip install -r requirements.txt
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
```

**Hugging Face Spaces**
```bash
git remote add hf https://huggingface.co/spaces/harshaali1/finsight-ai
git push hf main
```

---

## Troubleshooting

**`ModuleNotFoundError: sentence_transformers`**
```bash
pip install sentence-transformers torch
```

**ChromaDB connection error**
```bash
rm -rf data/chroma_db
python run_demo.py --mode quick
```

**No articles scraped** — check `data/investopedia_categories.txt` exists and test a single fetch:
```bash
python -c "from src.data_collection.investopedia_scraper import InvestopediaScraper; s=InvestopediaScraper(); print(s.scrape_article('https://www.investopedia.com/terms/s/stock.asp', 'Test'))"
```

**Port 8000 in use**
```bash
lsof -ti:8000 | xargs kill -9
# or
uvicorn app.main:app --port 8001
```

---

## Roadmap

**Done**
- Scraping pipeline, semantic search engine, FastAPI backend, Streamlit UI, Docker deployment

**In progress**
- User auth, search history, advanced filtering, PDF export

**Planned**
- Fine-tuning the embedding model on financial-domain text
- A generation layer on top of retrieval (this is what would make it an actual RAG system)
- Multi-language support, topic clustering

---

## Contributing

```bash
git checkout -b feature/your-feature
git commit -m "Add feature"
git push origin feature/your-feature
```

Please include tests for new features, follow PEP 8, and add type hints/docstrings.

---

## License

MIT — see [LICENSE](LICENSE).

---

## Contact

**Author:** Harshali Thakur
**GitHub:** [@harshaali1](https://github.com/harshaali1)
**LinkedIn:** [harshali-thakur](https://linkedin.com/in/harshali-thakur-576753274)
**Portfolio:** [portfolio-tau-three-53.vercel.app](https://portfolio-tau-three-53.vercel.app)
