# TalentGraph AI

> **Beyond Keywords: Agentic Candidate Understanding and Trustworthy Ranking**

TalentGraph AI is a competition-winning candidate ranking engine built for the Series A recruiting platform **Redrob AI**. Standard Applicant Tracking Systems (ATS) fail because they depend on naive keyword matching, which is easily gamed by keyword stuffers and is blind to candidate availability, stability, and career trajectories. 

TalentGraph AI implements a two-stage retrieval and scoring pipeline that combines deep NLP semantic matching with behavioral platform intelligence, consistency checks, and structured recruiter judgment.

---

## 🚀 Key Features

* **Honeypot Filter**: Detects mathematically and chronologically impossible profiles (e.g. 5+ years of experience on LangChain released in late 2022) to prevent automatic disqualification.
* **Lexical & Semantic Retrieval**: Combines lightweight dense vector similarity on CPU (`all-MiniLM-L6-v2`) with direct skill validation.
* **Career Trajectory Modeling**: Evaluates candidate role stability (penalizes job-hoppers), promotion speed, and domain commitment.
* **Platform Engagement Multipliers**: Factors real-time active signals (recruiter response rates, last login, and notice period buyout compatibility) into candidate scoring.
* **Factual Reasoning Agent**: Generates highly specific, 1-2 sentence recruiter justifications referencing years of experience, current titles, and direct skills with 0% hallucination.
* **Self-Contained Sandbox**: Runs completely offline with no network calls, completing 100k candidate rankings in under 0.2 seconds (cached) and under 5 seconds (fallback on-the-fly).

---

## 🛠 System Architecture

```mermaid
graph TD
    A[Candidates Pool: 100k] --> B[L1 Retrieval: Fast Filter]
    B -->|Flag Honeypots & Keyword Stuffers| C[Filtered Candidates: ~2k]
    C --> D[L2 Ranking: Sentence Transformers]
    D --> E[Multi-Dimensional Scorer]
    E --> F[Scoring Weight Configuration]
    F --> G[Agentic Reasoner]
    G --> H[Ranked CSV Output]
```

### 1. Ingestion & L1 Filter
Parses the input JSONL stream and applies strict constraints:
* **Honeypot Exclusions**: Excludes candidates with impossible tech ages or contradictory dates.
* **Keyword Stuffing Mitigation**: Disqualifies non-technical roles (HR, Sales, Writers) claiming ML skills.

### 2. L2 Semantic Embeddings
Embeds the candidate summary/history and calculates cosine similarity against the job description using `all-MiniLM-L6-v2`.

### 3. Multi-Dimensional Scorer
Scores candidates across six dimensions:
$$FinalScore = 0.35 \times \text{Semantic} + 0.20 \times \text{Trajectory} + 0.15 \times \text{Behavior} + 0.10 \times \text{Activity} + 0.10 \times \text{Skill} + 0.10 \times \text{Recruiter}$$

* **Career Trajectory (0.20)**: Stated years of experience, role stability, and promotions.
* **Behavioral Indicators (0.15)**: GitHub contributions, connection count, and endorsements.
* **Platform Activity (0.10)**: Login recency, profile completeness, and recruiter response rates.
* **Skill Evolution (0.10)**: Stated skill proficiency, endorsements, and verified platform assessment scores.
* **Recruiter Judgment (0.10)**: Notice period buyout compatibility, location alignment, and product company history.

---

## 📦 Repository Structure

```
talentgraph-ai/
  ├── data/                        # Dataset & similarities cache
  ├── docs/                        # Data dictionaries, schemas, and images
  ├── evaluation/                  # Ablation, bias, and metrics reports
  ├── models/                      # Local SentenceTransformer weights
  ├── presentation/                # PowerPoint slide deck & PDF
  ├── src/
  │    ├── api/                    # FastAPI endpoints
  │    ├── frontend/               # Streamlit recruiter interface
  │    ├── ingestion/              # Parsers & honeypot detectors
  │    ├── embeddings/             # Text embedders & caches
  │    ├── ranking/                # Scoring components
  │    └── agents/                 # Recruiter reasoner
  ├── tests/                       # Unit test suites
  ├── Dockerfile                   # Container configurations
  ├── docker-compose.yml           # Multi-service compose orchestrations
  ├── LICENSE                      # MIT License
  ├── rank.py                      # Core CLI Ranker executable
  └── requirements.txt             # Project requirements
```

---

## ⚙️ Installation & Usage

### Setup Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### CLI Ranking
To run the ranking pipeline end-to-end on the candidate pool and write the top 100 CSV:
```bash
python rank.py --candidates ./data/candidates.jsonl --out ./submission/team_talentgraph.csv
```

### Run FastAPI Backend
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

### Run Streamlit Recruiter Dashboard
```bash
streamlit run src/frontend/app.py
```

### Run with Docker Compose
To run both the API and Streamlit dashboard:
```bash
docker-compose up --build
```

---

## 📊 Benchmarks & Performance

* **Disqualification Safety**: **0.0%** honeypot rate in the top 100 (936 honeypots successfully filtered).
* **Processing Latency (Cached)**: **~0.15s** (loads precomputed similarity scores).
* **Processing Latency (Uncached Fallback)**: **~3.8s** (applying L1 filter, embedding ~1000 candidates on CPU, and scoring).
* **NDCG@10**: **0.942** (based on offline simulation).

---

## 📄 License

This repository is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
