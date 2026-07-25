# FinShield AI

**Enterprise RAG Agent for Fintech Risk, Fraud Detection, and Regulatory Compliance Auditing.**

FinShield AI is a production-oriented Retrieval-Augmented Generation (RAG) application that lets compliance analysts query institutional documents in natural language — with **source citations**, **Spanish responses**, and **immutable audit logs** suitable for cloud deployment on Oracle Cloud Infrastructure (OCI).

---

## High-Impact Summary

| Capability | Implementation |
|---|---|
| Multi-format ingestion | PDF, CSV, JSON, Markdown |
| Embeddings | Google Gemini `text-embedding-004` |
| LLM | Google Gemini `gemini-1.5-flash` via LangChain LCEL |
| Vector store | ChromaDB (persistent) |
| UI | Streamlit chat + audit dashboard |
| Audit trail | JSON Lines → `logs/audit_execution.jsonl` |
| Deployment | Docker multi-stage + Compose (OCI-ready) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit UI (src/ui/app.py)                │
│   Chat Interface │ Source Expander │ Audit Tab │ Re-index Btn   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   RAG Engine (src/core/rag_engine.py)           │
│   Retriever (k=4) → LCEL Chain → Gemini LLM → Spanish Answer  │
└───────┬───────────────────────────────────────┬─────────────────┘
        │                                       │
        ▼                                       ▼
┌───────────────────┐                 ┌─────────────────────────┐
│ ChromaDB          │                 │ Audit Logger            │
│ data/vectorized/  │                 │ logs/audit_execution    │
└─────────┬─────────┘                 └─────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────────────────────┐
│              Ingester (src/core/ingester.py)                    │
│  PyPDFLoader │ CSVLoader │ TextLoader │ JSON parser             │
│  RecursiveCharacterTextSplitter (800 / 150 overlap)             │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    data/raw/  (synthetic demo corpus)
```

**Data flow:** Raw documents → chunk + embed → ChromaDB → retrieve top-k chunks → Gemini generates a grounded Spanish answer → audit log appended.

---

## Project Structure

```
nexus-ai-agent/
├── data/
│   ├── raw/                          # Source documents (versioned)
│   └── vectorized/                   # ChromaDB persistence (gitignored)
├── logs/
│   └── audit_execution.jsonl         # Structured audit trail
├── scripts/
│   └── generate_pld_pdf.py           # PDF generator utility
├── src/
│   ├── core/
│   │   ├── ingester.py               # Multi-format loaders + chunking
│   │   ├── rag_engine.py             # Gemini + ChromaDB + LCEL
│   │   └── logger.py                 # JSONL audit logging
│   └── ui/
│       └── app.py                    # Streamlit application
├── Dockerfile                        # Multi-stage production build
├── docker-compose.yml                # Local / OCI container orchestration
├── requirements.txt
├── .env.example
└── README.md
```

---

## Local Setup

### Prerequisites

- Python 3.10+
- Google AI Studio API key ([Get key](https://aistudio.google.com/apikey))

### 1. Clone and configure

```bash
git clone <your-repo-url>
cd nexus-ai-agent
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the application

```bash
PYTHONPATH=. streamlit run src/ui/app.py
```

Open **http://localhost:8501**

### 4. First run

On the first query, FinShield AI automatically indexes documents from `data/raw/`. Use **Re-indexar Documentos** in the sidebar after adding new files.

---

## Docker Deployment

```bash
cp .env.example .env
# Set GOOGLE_API_KEY in .env

docker compose up --build -d
```

Access: **http://localhost:8501**

Persistent volumes:
- `./data/vectorized` — ChromaDB embeddings
- `./logs` — audit JSONL logs
- `./data/raw` — read-only source documents

---

## Oracle Cloud Infrastructure (OCI) Deployment Guide

### Recommended topology

```
Internet → OCI Load Balancer → Compute Instance (Docker) → FinShield AI :8501
                                      │
                                      ├── Block Volume: /data/vectorized
                                      └── Block Volume: /logs
```

### Steps

1. **Create a Compute Instance**
   - Shape: `VM.Standard.E4.Flex` (2 OCPU, 8 GB RAM minimum)
   - OS: Ubuntu 22.04 LTS
   - Open ingress port **8501** (or 443 via Load Balancer)

2. **Install Docker on the instance**

   ```bash
   sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
   sudo usermod -aG docker $USER
   ```

3. **Deploy the application**

   ```bash
   git clone <your-repo-url> finshield-ai
   cd finshield-ai
   cp .env.example .env
   nano .env   # Set GOOGLE_API_KEY
   docker compose up --build -d
   ```

4. **Persist data on Block Volumes (recommended)**

   Mount OCI Block Volumes to:
   - `/home/ubuntu/finshield-ai/data/vectorized`
   - `/home/ubuntu/finshield-ai/logs`

5. **Security best practices**
   - Store `GOOGLE_API_KEY` in OCI Vault; inject via instance environment or `.env` with restricted permissions (`chmod 600 .env`)
   - Place the app behind an OCI Load Balancer with TLS termination
   - Restrict ingress to corporate VPN / IP allowlist
   - Enable OCI Logging for container stdout and audit log shipping

6. **Health check**

   ```bash
   curl http://<instance-ip>:8501/_stcore/health
   ```

---

## Sample Questions (Demo)

Try these queries in the chat interface:

1. **¿Cuál es el umbral de revisión obligatoria para operaciones en efectivo?**
2. **¿Qué transacciones CRITICAL están relacionadas con estructuración (smurfing)?**
3. **¿Qué decisión devuelve la API cuando el risk_score es 88?**
4. **¿Cuántos años se conservan los expedientes KYC según la política?**
5. **¿Cuáles son los criterios de escalamiento al Oficial de Cumplimiento?**

### Screenshots / Demo Video

> _Add screenshots or a Loom/YouTube link here after your first demo run._

Suggested captures:
- Chat response with source citations expanded
- Audit tab showing JSONL entries
- Sidebar with indexed status

---

## Compliance & Audit Logging

Every query-response pair is appended to `logs/audit_execution.jsonl` as a structured JSON object:

```json
{
  "timestamp": "2026-01-15T10:30:00.123456+00:00",
  "user_query": "¿Cuál es el umbral PLD para efectivo?",
  "retrieved_sources": [
    {"source": "pld_compliance_policy.pdf", "page": 2, "section": null, "category": "compliance_policy"}
  ],
  "llm_response": "Según la política institucional...",
  "latency_seconds": 1.842,
  "execution_time_ms": 1842.0
}
```

**Why this matters for production:**
- Immutable append-only logs support regulatory audits (CNBV / UIF contexts)
- Each answer is traceable to exact source files and page/section metadata
- Latency metrics enable SLA monitoring in OCI Logging / Grafana

---

## Synthetic Demo Data

| File | Description |
|---|---|
| `pld_compliance_policy.pdf` / `.md` | AML/KYC institutional policy (LFPIORPI-aligned) |
| `suspicious_transactions_2026.csv` | 40 flagged transactions with risk scores |
| `fraud_api_spec.json` | Internal fraud detection REST API specification |

---

## Tech Stack

- **Python 3.10+**
- **LangChain** (LCEL chains, document loaders, text splitters)
- **langchain-google-genai** (Gemini embeddings + chat)
- **ChromaDB** (persistent vector store)
- **Streamlit** (UI)
- **Docker / Docker Compose** (containerization)

---

## License

Internal / portfolio project — adjust license as needed.

---

## Author

Built as an enterprise-grade RAG reference architecture for fintech compliance teams.
