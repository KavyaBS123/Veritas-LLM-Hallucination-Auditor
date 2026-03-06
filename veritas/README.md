# Veritas: LLM Hallucination Auditor

Veritas is a production-ready middleware designed to audit and verify factual claims made by Large Language Models (LLMs). It extracts atomic facts from raw LLM output, retrieves independent evidence from an indexed knowledge corpus, and verifies the claims using Natural Language Inference (NLI). 

## Architecture

Veritas consists of a decoupled Python FastAPI backend and a Next.js React frontend.

* **Claim Extractor**: Decomposes text into atomic factual claims utilizing linguistic dependency parsing (via `spaCy`) to filter subjective opinions.
* **Claim Normalizer**: Canonicalizes text dates, numbers, and named entities.
* **Hybrid Retriever**: Retrieves top supporting passages from a local indexed knowledge base utilizing FAISS (dense vector) and BM25 (sparse lexical) retrieval mechanisms.
* **Verification Engine**: Classifies the relationships between claims and retrieved evidence using a state-of-the-art HuggingFace Transformers NLI pipeline.
* **Truth Likelihood Scorer**: Weighs support/refutation confidence against retrieval relevance to produce an overall text reliability score.

## Getting Started

### Prerequisites

* Docker & Docker Compose
* Alternatively, Python `3.11+` and Node.js `20+` 

### Running Locally (Docker Recommended)

You can spin up both the backend API and the frontend dashboard using Docker Compose:

```bash
docker-compose up --build
```

The frontend will be available at `http://localhost:3000`
The backend API docs will be at `http://localhost:8000/docs`

### Running Locally (Manual Setup)

**1. Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Or `.\venv\Scripts\activate` on Windows
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**2. Frontend**
```bash
cd frontend
npm install --legacy-peer-deps
npm run dev
```

## API Endpoint Usage

**Endpoint**: `POST /audit`
**Content-Type**: `application/json`

```json
{
  "text": "The Eiffel Tower is located in Paris, France."
}
```

Response:
```json
{
  "claims": [
    {
      "claim": "The Eiffel Tower is located in Paris, France.",
      "status": "Supported",
      "confidence": 0.98,
      "evidence": [...],
      "truth_score": 0.99,
      "highlight_color": "green"
    }
  ],
  "overall_reliability": 0.99
}
```

## Running the FEVER Benchmark

To evaluate the mathematical correctness and accuracy of the auditor on the FEVER dataset:
```bash
cd backend
python benchmark.py
```
