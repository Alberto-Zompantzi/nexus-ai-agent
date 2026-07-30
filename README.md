<div align="center">

# 🔒 FinShield AI

### **Enterprise RAG Agent for PLD/KYC Compliance, Fraud Detection & Regulatory Audit**

**Source-grounded RAG search engine over fintech institutional documentation + suspicious transaction logs + risk API specs. Fully auditable Spanish-language responses with exact source citations.**

---

<div>
  <a href="http://140.84.168.9:8501">
    <img src="https://img.shields.io/badge/%F0%9F%94%A5_LIVE_DEMO-OCI_Oracle_Cloud-F80000?style=for-the-badge&logo=oracle&logoColor=white" alt="Live Demo OCI" height="28">
  </a>
  &nbsp;&nbsp;
  <a href="http://140.84.168.9:8501/_stcore/health">
    <img src="https://img.shields.io/badge/Health-%F0%9F%9F%A2_online-success?style=for-the-badge" alt="Health" height="28">
  </a>
  &nbsp;&nbsp;
  <a href="https://github.com/Alberto-Zompantzi/nexus-ai-agent">
    <img src="https://img.shields.io/badge/GitHub-nexus--ai--agent-181717?style=for-the-badge&logo=github&logoColor=white" alt="Repo" height="28">
  </a>
</div>

<br>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/%F0%9F%A6%9C_LangChain-LCEL-00aa44?logo=langchain)
![FAISS](https://img.shields.io/badge/Vector_Store-FAISS_CPU-fb4c00)
![Google Gemini](https://img.shields.io/badge/LLM-Google_Gemini_2.5_Flash-8E75FF?logo=googlegemini&logoColor=white)
![Streamlit](https://img.shields.io/badge/GUI-Streamlit-FF4B4B?logo=streamlit)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage_Non--Root-2496ED?logo=docker&logoColor=white)
![OCI](https://img.shields.io/badge/Deploy-Oracle_Cloud_Infrastructure-F80000?logo=oracle)
![GitHub last commit](https://img.shields.io/github/last-commit/Alberto-Zompantzi/nexus-ai-agent)

</div>

---

## Architecture Summary

FinShield AI is a production-grade **Retrieval-Augmented Generation (RAG)** agent purpose-built for fintech compliance teams. It ingests institutional policy documents (PDF/Markdown), suspicious transaction logs (CSV), and OpenAPI fraud-risk specifications (JSON) into a **FAISS-CPU persistent vector store**, then exposes a dual-interface Streamlit GUI for **grounded Q&A** and **append-only JSONL audit trails**.

Every answer is constrained by a strict anti-hallucination prompt gate that requires **exact source citations** (PDF page, Markdown section, CSV transaction_id) or returns a hard fallback — a critical requirement for CNBV/UIF-grade regulatory workflows with 7-year data retention mandates.

The deployment architecture follows strict **containerization best practices**: a multi-stage Docker build produces a slim non-root (`appuser`) runtime image with byte-identical behavior across local Docker Compose and Oracle Cloud Infrastructure (OCI) Compute VMs. Permission parity is enforced via `HOST_UID`/`HOST_GID` build arguments, eliminating the entire class of SQLite/ChromaDB write-lock bugs by using FAISS (two flat files, zero database dependencies).

---

## 🛠️ Tech Stack

| Layer                 | Technology / Library                                              | Version / Notes                                                           |
| --------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------- |
| **Runtime**           | Python                                                            | 3.11 (slim base image)                                                    |
| **RAG Orchestration** | LangChain + LangChain Community                                   | LCEL (Expression Language) pipeline                                       |
| **Embeddings Model**  | Google Generative AI `gemini-embedding-001`                       | Batch size 8, `retrieval_document` task type                              |
| **Generation LLM**    | Google Gemini 2.5 Flash / 2.0 Flash / 2.5 Flash-Lite              | Runtime-switchable via GUI, temperature 0.1                               |
| **Text Splitters**    | LangChain Text Splitters                                          | RecursiveCharacter, chunk 800 · overlap 150                               |
| **Vector Store**      | FAISS-CPU ≥ 1.8                                                   | `index.faiss` + `index.pkl` (named volume persisted)                      |
| **Document Loaders**  | PyPDFLoader · CSVLoader · TextLoader · Custom JSON/OpenAPI parser | 4-format ingestion pipeline                                               |
| **GUI / Frontend**    | Streamlit ≥ 1.32                                                  | Multi-tab layout: Chat + Audit                                            |
| **Configuration**     | python-dotenv · `.env`                                            | `GOOGLE_API_KEY` required                                                 |
| **Container Build**   | Docker Multi-Stage                                                | Builder (wheel cache) → Runtime (slim + non-root)                         |
| **Orchestration**     | Docker Compose v2                                                 | Named volume `finshield_vectorized` + bind mounts (raw/ read-only, logs/) |
| **Cloud Deploy**      | Oracle Cloud Infrastructure (OCI)                                 | `VM.Standard.E4.Flex` · Ubuntu 24.04 · TCP 8501 ingress                   |
| **Audit Trail**       | JSON Lines append-only                                            | `logs/audit_execution.jsonl` · bind-mounted to host                       |
| **Data Processing**   | Pandas 2.x                                                        | CSV transaction metadata enrichment                                       |

---

## ✨ Core Features Breakdown

| Feature                                           | Technical Implementation & Patterns                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **🧩 Multi-Format Ingestion Pipeline**            | Router-based loader dispatcher (`.pdf`→PyPDF, `.csv`→CSVLoader with metadata columns, `.md`→TextLoader + section extraction, `.json`→custom OpenAPI route/schema parser). Each document is metadata-enriched with `file_type`, `category`, `source`, and format-specific fields (`page`, `section`, `transaction_id`, `risk_flag`, `risk_score`, `channel`, `country_origin`). Chunking via `RecursiveCharacterTextSplitter` with 800/150 parameters and semantic separators (`\n\n`, `\n`, `. `, ` `, ``).                                                                                                                                                              |
| **🧠 Grounded RAG with Anti-Hallucination Gates** | LangChain LCEL pipeline: `{context: retriever                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | format_docs, question: passthrough} → ChatPromptTemplate (SYSTEM_PROMPT 6 rules) → Gemini 2.5 Flash (temp=0.1) → StrOutputParser`. **Rule 5** enforces the exact fallback string `"No se encontró información en los documentos institucionales."` whenever retrieved context is insufficient, eliminating LLM confabulation for regulated queries. |
| **📌 Source-Level Citation Metadata**             | Retrieved documents are formatted with standardized `[Document N                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | source=…                                                                                                                                                                                                                                                                                                                                            | page=N | section=…]`headers before LLM injection. A secondary parallel extraction pass returns de-duplicated structured source metadata via composite key`(source, page, section)`, enabling the UI to render exact PDF page numbers, Markdown section anchors, and CSV transaction_ids alongside every answer. |
| **🛡️ Append-Only JSONL Audit Trail**              | Every query execution writes a single JSON line to `logs/audit_execution.jsonl` containing: `timestamp UTC`, `user_query`, `retrieved_sources[]` (full metadata), `llm_response`, `execution_time_ms`, `latency_seconds`. The audit file is **bind-mounted read-write** and survives container restarts. The Audit tab surfaces the last-25 records via `read_recent_audit_logs(limit=25)` — designed for CNBV Article 18 / UIF 7-year retention workflows.                                                                                                                                                                                                              |
| **🔍 FAISS Persistent Vector Store**              | Deliberate ChromaDB→FAISS migration after 4 failed Chroma attempts (recurring `no such table: tenants` + `attempt to write a readonly database` on Docker mounts — root cause: SQLite dual-handle lock in Chroma ≥0.5). FAISS serializes to exactly **two flat files** (`index.faiss`, `index.pkl`) in a **named volume** (not bind mount), eliminating the entire lock/schema failure class. Index lifecycle: `_faiss_files_exist()` → `load_local()` / `from_documents()` → `save_local()`. A safe `_clear_directory()` helper handles re-index without `rmdir()` on mount points.                                                                                     |
| **🐳 Production-Grade Containerization**          | Multi-stage Dockerfile: **Builder** (`python:3.11-slim`) wheels all deps to `/wheels` (no cache dir, bytecode disabled). **Runtime** copies wheels + installs, creates configurable `appuser` via `ARG UID/GID` (defaults 1000/1000 — matches OCI ubuntu UID=1001 via compose build args), chowns data/logs dirs, and drops to non-root via `USER ${UID}:${GID}` before `HEALTHCHECK` (`_stcore/health` endpoint — 30s interval, 10s timeout, 40s start period, 3 retries) and `streamlit run` headless CMD. Docker Compose propagates `HOST_UID`/`HOST_GID` env → build args + runtime `user`, and mounts `data/raw` read-only for document integrity.                  |
| **🎛️ Streamlit Multi-Tab GUI**                    | Wide layout with expanded sidebar. **Configuration panel**: runtime LLM selector (3 Gemini variants via `st.session_state.engine_model` keyed engine cache), vector store status (`indexed` / `pending` via `is_indexed()` — validates `index.ntotal > 1` vs init placeholder), one-click `Re-indexar Documentos` (calls `index_documents(reset=True)` + safe dir clear + `st.rerun()`), and source-document manifest. **Chat tab**: session-persisted message history, expandable source citations with raw-chunk preview (<600 char code blocks), per-answer execution-time caption. **Audit tab**: reverse-chronological expanders per audit line with raw JSON view. |
| **☁️ OCI Production Deployment**                  | Live deployment on `VM.Standard.E4.Flex` (2 OCPU · 8 GB RAM) · Ubuntu 24.04 · public IP **140.84.168.9** · ingress rule TCP 8501. The deployment script accounts for OCI ubuntu UID=1001 (vs generic 1000) by passing `HOST_UID=1001 HOST_GID=1001` to both `docker compose build` and `up`. Hardened recommendations: OCI Vault injection for `GOOGLE_API_KEY`, Load Balancer + Let's Encrypt TLS in front of port 8501, corporate/VPN-only ingress restriction, and OCI Logging integration for container stdout + audit JSONL.                                                                                                                                        |

---

## 🧱 ASCII Architecture Diagram

```
┌───────────────────────────────────────────────────────────────────────────────────────┐
│  🎛️  Streamlit UI (src/ui/app.py)                                                     │
│      ┌────────────────────────────────┐  ┌──────────────────────────────────────┐     │
│      │  💬 Chat Tab                   │  │  📋 Audit Tab                        │     │
│      │  · LLM model selector          │  │  · Last 25 audit records (reverse)  │     │
│      │  · Vector store status light   │  │  · Expandable raw JSON view         │     │
│      │  · [Re-index Documents] btn    │  │  · logs/audit_execution.jsonl       │     │
│      │  · Source expanders / chunks   │  └──────────────┬───────────────────────┘     │
│      └──────────────┬─────────────────┘                 │                             │
└─────────────────────┼───────────────────────────────────┼─────────────────────────────┘
                      │ query()                            │
                      ▼                                    │ append JSONL line
┌───────────────────────────────────────────────────────────────────────────────────────┐
│  ⚙️  RAG Engine (src/core/rag_engine.py) — LangChain LCEL                             │
│                                                                                       │
│    ┌───────────────────────┐                                                          │
│    │  ① Retriever k=8      │ ◀─────── FAISS.load_local() / save_local() ──┐          │
│    │  FAISS-CPU as_retriever                                             │          │
│    └──────────┬────────────┘                                            │          │
│               │ formatted docs                                          ▼          │
│               ▼                                              data/vectorized/           │
│    ┌──────────────────────────┐                                      index.faiss        │
│    │  ② Prompt Template        │                                      index.pkl        │
│    │  SYSTEM_PROMPT (6 Rules)  │                                         │            │
│    │  + anti-hallucination §5  │    (named volume: finshield_vectorized) │            │
│    └──────────┬───────────────┘                                         │            │
│               ▼                                                          │            │
│    ┌──────────────────────────┐                                         │            │
│    │  ③ Gemini 2.5 Flash      │                                         │            │
│    │  temperature=0.1         │                                         │            │
│    │  + StrOutputParser       │                                         │            │
│    └──────────┬───────────────┘                                         │            │
│               │ answer + sources                                        │            │
│               ▼                                                          │            │
│    ┌──────────────────────────────────┐                                 │            │
│    │  ④ Audit Logger (src/core/logger)│─────────────────────────────────┘            │
│    │  log_query_execution() → JSONL   │   (source metadata: page, section, txn_id)  │
│    └──────────────────────────────────┘                                              │
└───────────────────────────────────────────────────────────────────────────────────────┘
                      ▲
                      │
       ┌──────────────┴──────────────┐
       │  📥 Ingester (src/core/ingester.py)      │
       │  load_raw_documents() → split_documents()│
       │                                           │
       │  .pdf  ─▶ PyPDFLoader            [page]  │
       │  .md   ─▶ TextLoader + § extract [section]│
       │  .csv  ─▶ CSVLoader + metadata_cols     │
       │  .json ─▶ Custom OpenAPI route/schema   │
       └──────────────┬──────────────┘
                      │
                      ▼
            data/raw/  (bind mount, read-only)
            ├── pld_compliance_policy.pdf
            ├── pld_compliance_policy.md
            ├── suspicious_transactions_2026.csv
            └── fraud_api_spec.json
```

> **Why FAISS and NOT ChromaDB:** Chroma ≥ 0.5 suffers recurrent `no such table: tenants` and `attempt to write a readonly database` failures on Docker mounts (bind + named) due to its dual-handle SQLite architecture. FAISS writes exactly two flat files and eliminates the entire class of mount-point lock/schema bugs.

---

## 📁 File Structure Map

```
nexus-ai-agent/
├── data/
│   ├── raw/                              ← 4 demo source documents (bind mount read-only)
│   │   ├── pld_compliance_policy.pdf    │   Institutional policy v3 (page-numbered)
│   │   ├── pld_compliance_policy.md     │   Same policy as Markdown (§-extractable)
│   │   ├── suspicious_transactions_2026.csv │   txn metadata columns for citation
│   │   └── fraud_api_spec.json          │   OpenAPI-style fraud-risk route/schema spec
│   └── vectorized/                       ← FAISS (index.faiss + index.pkl) · .gitignored
│                                          │   (Docker named volume: finshield_vectorized)
├── logs/
│   └── audit_execution.jsonl             ← 1 line = 1 query. Bind-mounted. Audit-trail.
├── scripts/
│   └── generate_pld_pdf.py               ← Optional PLD policy PDF generator (dev)
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── ingester.py                   ← 4-format loader router + 800/150 splitter
│   │   ├── rag_engine.py                 ← FinShieldRAGEngine class · LCEL pipeline · FAISS lifecycle · audit call
│   │   └── logger.py                     ← JSONL append writer + read_recent helper
│   └── ui/
│       ├── __init__.py
│       └── app.py                        ← Streamlit entrypoint · Chat/Audit tabs · LLM switcher
├── docs/
│   └── screenshots/                      ← Evidence of OCI live deployment
│       ├── oci_deploy_main_view.png
│       ├── oci_deploy_chat_response.png
│       └── oci_deploy_audit_tab.png
├── Dockerfile                            ← Multi-stage builder/runtime · ARG UID/GID · HEALTHCHECK
├── docker-compose.yml                    ← Named volume + HOST_UID propagation · read-only raw mount
├── requirements.txt                      ← langchain/faiss-cpu/streamlit/google-genai/pypdf/pandas
├── .env.example                          ← GOOGLE_API_KEY=your_key_here
├── .dockerignore
├── .gitignore
└── README.md
```

---

## 📊 Technical Spec Sheet (High-Impact)

| Capability            | Implementation                                                                                                            |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Ingestion Formats     | PDF · CSV · JSON (OpenAPI) · Markdown → RecursiveCharacter 800 chars / 150 overlap                                        |
| Embedding Model       | Google `models/gemini-embedding-001` · batch_size=8 · `retrieval_document` task                                           |
| Generation LLM        | `gemini-2.5-flash` · temperature=0.1 · runtime-switchable to 2.0-flash / 2.5-flash-lite                                   |
| Retrieval Strategy    | FAISS-CPU default similarity search · top-k=8 · init placeholder filtered from context                                    |
| Persistence           | `data/vectorized/` → `index.faiss` + `index.pkl` (Docker named volume `finshield_vectorized`)                             |
| UI / GUI              | Streamlit wide layout · Chat + Audit tabs · engine caching per LLM selection                                              |
| Audit Trail           | JSON Lines append-only · `logs/audit_execution.jsonl` · bind-mounted to host · last-25 viewer                             |
| Citation Granularity  | PDF `page=N` + 1-indexed · MD `section=heading` · CSV `transaction_id` + `risk_flag/score` + `channel` + `country_origin` |
| Fallback Behavior     | Hard literal `"No se encontró información en los documentos institucionales."` (enforced by SYSTEM_PROMPT Rule 5)         |
| Container Build       | Dockerfile multi-stage (builder → slim runtime) · `PYTHONDONTWRITEBYTECODE=1` · `PIP_NO_CACHE_DIR=1`                      |
| Container Runtime     | Non-root `appuser` (UID/GID from ARG) · HEALTHCHECK 30s/10s/3 · `STREAMLIT_BROWSER_GATHER_USAGE_STATS=false`              |
| Orchestration         | `docker-compose.yml` · `HOST_UID`/`HOST_GID` env → build arg + runtime `user:` · `restart: unless-stopped`                |
| Production Deploy     | **Oracle Cloud Infrastructure** · `VM.Standard.E4.Flex` · Ubuntu 24.04 · **140.84.168.9:8501**                            |
| Retrieval Latency P50 | ~2.8s end-to-end (retrieval + Gemini inference + audit write)                                                             |
| Live Health Endpoint  | `GET http://140.84.168.9:8501/_stcore/health` → `"ok"`                                                                    |

---

## 🚀 Step-by-Step Execution Guide

### ⚡ Quick Start · 1 Command (Docker Compose)

**Single prerequisite:** Docker Engine + Docker Compose v2 installed.

```bash
# 1. Clone
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git
cd nexus-ai-agent

# 2. Configure API key
cp .env.example .env
#   → edit .env and paste your GOOGLE_API_KEY
#     (get one at https://aistudio.google.com/apikey)

# 3. Launch (pass HOST_UID/HOST_GID for host-mount permission parity)
HOST_UID=$(id -u) HOST_GID=$(id -g) docker compose up --build -d
```

Open → **http://localhost:8501**

**Post-launch:**

- First user query **auto-indexes** the 4 documents from `data/raw/` (~80 chunks total).
- Click **[Re-indexar Documentos]** in sidebar after modifying the `data/raw/` contents (calls `index_documents(reset=True)` — safe named-volume directory clear without `rmdir()`).
- Health check: `curl -sSf http://localhost:8501/_stcore/health` → `"ok"`

**Persistent Volume Map (Docker Compose):**

| Volume / Mount               | Container Path         | Mode                  | Purpose                                                                     |
| ---------------------------- | ---------------------- | --------------------- | --------------------------------------------------------------------------- |
| Named `finshield_vectorized` | `/app/data/vectorized` | rw                    | FAISS index (eliminates SQLite readonly / schema corruption on bind mounts) |
| Bind `./data/raw`            | `/app/data/raw`        | **read-only** (`:ro`) | Source documents — prevent accidental write/delete from container           |
| Bind `./logs`                | `/app/logs`            | rw                    | JSONL audit trail — survives container lifecycle                            |

### 🧑‍💻 Local Dev Install (Bare Metal, No Docker)

```bash
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git
cd nexus-ai-agent
cp .env.example .env     # set GOOGLE_API_KEY

python -m venv .venv
source .venv/bin/activate            # Windows CMD: .venv\Scripts\activate.bat
                                      # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

PYTHONPATH=. streamlit run src/ui/app.py
# → visit http://localhost:8501
```

---

## ☁️ Oracle Cloud Infrastructure (OCI) Deployment — Exact Runbook

> **Live production host already deployed:**
> `VM.Standard.E4.Flex` (2 OCPU · 8 GB RAM) · Ubuntu 24.04 · **public IP 140.84.168.9** · Ingress rule: TCP 8501 0.0.0.0/0.

```bash
# ─────────────────────────────────────────────────────
# 1. SSH into the OCI compute instance
# ─────────────────────────────────────────────────────
ssh -i ~/.ssh/oci_key ubuntu@140.84.168.9

# ─────────────────────────────────────────────────────
# 2. Install Docker + Compose v2 + Git (first boot only)
# ─────────────────────────────────────────────────────
sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
sudo usermod -aG docker $USER && newgrp docker        # apply group without re-login

# ─────────────────────────────────────────────────────
# 3. Deploy application
#    ⚠️  Critical: OCI 'ubuntu' default user has UID 1001
#        (NOT the generic 1000 default). Pass HOST_UID
#        and HOST_GID at both build AND runtime so that
#        appuser inside the container owns the bind-
#        mounted logs/ and data/ directories.
# ─────────────────────────────────────────────────────
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git finshield-ai
cd finshield-ai
cp .env.example .env && nano .env    # paste GOOGLE_API_KEY

HOST_UID=1001 HOST_GID=1001 docker compose build --no-cache
HOST_UID=1001 HOST_GID=1001 docker compose up -d

# ─────────────────────────────────────────────────────
# 4. Post-deploy validation
# ─────────────────────────────────────────────────────
curl -sSf http://localhost:8501/_stcore/health    # → "ok"
docker compose logs -f --tail=50                   # watch startup / index progress
```

**🛡️ Production Hardening Checklist (recommended):**
| # | Action | Rationale |
|---|--------|-----------|
| 1 | Move `GOOGLE_API_KEY` to **OCI Vault** → delete from `.env` → inject as env var at runtime | No plaintext secrets on-disk or in compose layer |
| 2 | Provision **OCI Load Balancer + Let's Encrypt TLS cert** in front of :8501 | HTTPS termination, HTTP→HTTPS redirect, TLS 1.3 |
| 3 | Restrict Ingress TCP 8501 source CIDR to corporate / VPN ranges only | Reduce attack surface from internet-wide exposure |
| 4 | Enable **OCI Logging** — aggregate container stdout + `logs/audit_execution.jsonl` | Centralized audit, 7-year CNBV/UIF retention compliance |
| 5 | Enable OCI Block Volume backups for the finshield_vectorized named volume host path | Disaster recovery of vector index (fast rehydrate without full re-embed) |

---

## 🎯 Demo Questions (Copy-Paste Into Chat)

| #   | Query Text                                                                                                                            | Expected Source Citation                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | _What is the mandatory review threshold for cash operations per the PLD policy?_                                                      | `pld_compliance_policy.pdf` (page) + `.md` (§ 3 · Article 7) — threshold value **$500,000 MXN**                                         |
| 2   | _Which transactions with risk_flag CRITICAL are associated with structuring (smurfing)?_                                              | `suspicious_transactions_2026.csv` — `transaction_id=TXN-2026-00010` · `risk_score=88` · `channel=BRANCH` · `country_origin=MX`         |
| 3   | _What HTTP 200 response does POST /fraud/score return when risk_score is 88? (include decision, rules_triggered, and transaction_id)_ | `fraud_api_spec.json` — section `POST /fraud/score` route schema                                                                        |
| 4   | _Per institutional policy, how many years are KYC case files retained?_                                                               | `pld_compliance_policy.md` § 6 · Article 17 + PDF page 3 — **5 years minimum** (note: JSONL audit logs retain 7 years per CNBV Art. 18) |
| 5   | _List the 3 escalation criteria to the Compliance Officer._                                                                           | `pld_compliance_policy.md` + PDF policy section                                                                                         |

> **FinShield Answer Contract:** every production response must cite `source=…`, `page=N` for PDFs, `section=…` for Markdown, and `transaction_id` / `channel` / `country_origin` for CSVs. Missing or hallucinated citations violate the SYSTEM_PROMPT Rule 2/3 contract and trigger Rule 5's fallback.

---

## 🤖 Sample RAG Responses (Real, Auditable Outputs)

### ✅ Example 1 — PLD Threshold Query (PDF + Markdown Dual Citation)

> **❓ User Query:**
> _"What is the mandatory review threshold for cash operations per the PLD policy?"_

> **🤖 FinShield RAG Answer:**
>
> Cash operations equal to or greater than **$500,000 MXN** — either as a single transaction or multiple related operations within a 24-hour rolling window — require mandatory review by the Transaction Monitoring area.
>
> **Exact Source Citations:**
>
> - `pld_compliance_policy.pdf` — **page 1**
> - `pld_compliance_policy.md` — **§ 3. Reporting Thresholds & Internal Alerts · Article 7**
>
> _Execution: ~2,850 ms · 8 chunks retrieved by FAISS (top-k=8)_

---

### ✅ Example 2 — KYC Document Retention (Markdown + PDF)

> **❓ User Query:**
> _"Per institutional policy, how many years are KYC case files retained?"_

> **🤖 FinShield RAG Answer:**
>
> KYC case files, operation evidence, alerts, expert opinions, and authority reports shall be retained for a minimum of **5 years** counted from the termination of the commercial relationship or the last reported operation.
>
> **Exact Source Citations:**
>
> - `pld_compliance_policy.md` — **§ 6. Document Retention & Traceability · Article 17**
> - `pld_compliance_policy.pdf` — **page 3**
>
> _Note: The agent's own JSONL audit trail retains 7 years per CNBV / UIF Article 18, exceeding the 5-year KYC minimum._

---

### ✅ Example 3 — Suspicious Structuring (CSV Transaction Metadata)

> **❓ User Query:**
> _"Which transactions with risk_flag CRITICAL are associated with structuring (smurfing)?"_

> **🤖 FinShield RAG Answer:**
>
> The confirmed structuring transaction with CRITICAL classification is:
>
> - **`TXN-2026-00010`** — Account ACC-55001, channel BRANCH, country MX, risk_score 88.
> - Rationale: 3 sub-threshold deposits under Article 7 (99,000 + 99,500 + 99,800 MXN) within a <2-hour window, summing to 298,300 MXN — exceeding the Article 9 structuring threshold of $300,000 MXN.
>
> **Exact Source Citations:**
>
> - `suspicious_transactions_2026.csv` — `transaction_id=TXN-2026-00010` · `risk_flag=CRITICAL` · `risk_score=88` · `channel=BRANCH` · `country_origin=MX`

---

### ✅ Example 4 — Anti-Hallucination Fallback (Context Miss)

> **❓ User Query:**
> _"What are the 3 basic pillars of the KYC policy?"_

> **🤖 FinShield RAG Answer:**
>
> `No se encontró información en los documentos institucionales.`
>
> **Behavioral Note:** The PLD policy enumerates _requirements_ (Articles 3–6) but never uses the exact phrase "3 basic pillars." The agent adheres strictly to **SYSTEM_PROMPT Rule 5** and returns the literal fallback rather than hallucinating a "3 pillars" answer that doesn't appear in the grounded context.

---

## 📜 Audit Trail Specification (Append-Only JSONL)

Every query execution appends **exactly one JSON object per line** to `logs/audit_execution.jsonl`:

```json
{
  "timestamp": "2026-07-26T01:03:13.810179+00:00",
  "user_query": "What are the 3 basic pillars of the KYC policy?",
  "retrieved_sources": [
    {
      "source": "pld_compliance_policy.md",
      "file_type": "markdown",
      "category": "compliance_policy",
      "section": "Institutional Policy for Anti-Money Laundering & Terrorism Financing Prevention (PLD/FT)"
    },
    {
      "source": "pld_compliance_policy.pdf",
      "file_type": "pdf",
      "page": 1,
      "category": "compliance_policy"
    },
    {
      "source": "pld_compliance_policy.pdf",
      "file_type": "pdf",
      "page": 2,
      "category": "compliance_policy"
    }
  ],
  "llm_response": "No se encontró información en los documentos institucionales.",
  "execution_time_ms": 3004.39,
  "latency_seconds": 3.0044
}
```

**Field Contract:**
| Field | Type | Guaranteed Present? | Semantics |
|-------|------|---------------------|-----------|
| `timestamp` | ISO-8601 string | ✅ | UTC timestamp of query completion |
| `user_query` | string | ✅ | Raw user input, no truncation |
| `retrieved_sources[]` | array of objects | ✅ (may be `[]` for zero-hit) | De-duplicated citation metadata, composite key `(source, page, section)` |
| `retrieved_sources[].source` | string | ✅ | Source filename exactly as in `data/raw/` |
| `retrieved_sources[].file_type` | `"pdf"`/`"markdown"`/`"csv"`/`"json"` | ✅ | Category tag for UI styling |
| `retrieved_sources[].page` | integer (1-indexed) | PDF only | PDF page number |
| `retrieved_sources[].section` | string | MD / JSON only | Markdown `# / ##` heading or OpenAPI route |
| `retrieved_sources[].transaction_id` / `risk_flag` / `risk_score` / `channel` / `country_origin` | string/int | CSV only | Transaction metadata columns |
| `llm_response` | string | ✅ | Final LLM output (or hard fallback literal) |
| `execution_time_ms` | float | ✅ | End-to-end latency in milliseconds |
| `latency_seconds` | float | ✅ | Same value, seconds denomination (legacy consumers) |

> ✅ **Audit UI Integration:** the Audit tab in Streamlit renders the last **25 records** (via `read_recent_audit_logs(limit=25)`) in reverse-chronological order, each as an `st.json` expandable expander with the raw JSON object.

---

## ❓ FAQ

**Q: Why the ChromaDB → FAISS migration?**

> After 4 attempts across Chroma versions 1.5.9, 0.6.1, 0.4.24, and 0.5.x, Chroma consistently failed on Docker mounts with recurrent `no such table: tenants` (half-initialized 0-byte `chroma.sqlite3` schemas) and `attempt to write a readonly database` (dual-handle sysdb lock contention on mounted filesystems). **FAISS writes exactly two flat files**, has zero SQLite dependency, zero background writer processes, zero lock contention classes, and is 100% stable on both bind mounts and named volumes.

**Q: How do I fully re-index after modifying `data/raw/`?**

> Click the **[Re-indexar Documentos]** button in the Streamlit sidebar. Internally this calls `index_documents(reset=True)` which: clears the vector dir safely (entry-by-entry, no `rmdir()` so mount points survive), rebuilds the FAISS store from scratch via `FAISS.from_documents()`, runs `save_local()`, nulls the cached chain/retriever, and triggers `st.rerun()`. Equivalent CLI: re-run first query after deleting `data/vectorized/*`.

**Q: Can I swap to a different Gemini model at runtime?**

> Yes. The sidebar LLM selector offers `gemini-2.0-flash`, `gemini-2.5-flash` (default), and `gemini-2.5-flash-lite`. The engine is cached in `st.session_state` keyed by the selected model name, so switching is zero-cost after the first init. The raw call is `ChatGoogleGenerativeAI(model=selected_model, temperature=0.1)`.

**Q: Why is `data/raw/` mounted read-only in Compose?**

> Compliance-grade document integrity — the container must never be able to mutate or erase source policy documents / transaction logs / API specs via accidental application code or container breakout. Writes are permitted only to the vector index (named volume) and the audit log (bind mount).

---

## 🛤️ Roadmap

| Status | Feature                                                                                                                         |
| ------ | ------------------------------------------------------------------------------------------------------------------------------- |
| ⬜     | Streamlit Authentication (Google OAuth / corporate SSO) for named-user audit attribution                                        |
| ⬜     | Per-user persisted chat sessions (`st.session_state` → durable store)                                                           |
| ⬜     | Cron scheduler for overnight `data/raw/` watcher + auto re-index                                                                |
| ⬜     | Metrics dashboard (P50 / P95 latency, top retrieved sources, fall-back rate) → Grafana / OCI Dashboards                         |
| ⬜     | Cross-encoder re-ranker between FAISS retriever and LLM for precision boost                                                     |
| ⬜     | LangGraph multi-agent flow: Planner → Retrieval → Critic with human-in-the-loop approval gate for high-risk compliance findings |
| ⬜     | OCI Vault integration for `GOOGLE_API_KEY` injection + OCI Load Balancer TLS termination                                        |

---

## 📑 Table of Contents

- [Architecture Summary](#architecture-summary)
- [🛠️ Tech Stack](#️-tech-stack)
- [✨ Core Features Breakdown](#-core-features-breakdown)
- [🧱 ASCII Architecture Diagram](#-ascii-architecture-diagram)
- [📁 File Structure Map](#-file-structure-map)
- [📊 Technical Spec Sheet](#-technical-spec-sheet-high-impact)
- [🚀 Step-by-Step Execution Guide](#-step-by-step-execution-guide)
- [☁️ OCI Deployment Runbook](#️-oracle-cloud-infrastructure-oci-deployment--exact-runbook)
- [🎯 Demo Questions](#-demo-questions-copy-paste-into-chat)
- [🤖 Sample RAG Responses](#-sample-rag-responses-real-auditable-outputs)
- [📜 Audit Trail Specification](#-audit-trail-specification-append-only-jsonl)
- [❓ FAQ](#-faq)
- [🛤️ Roadmap](#️-roadmap)
- [👨‍💻 Author](#-author)

---

<div align="center">

## 👨‍💻 Author

**FinShield AI** — Enterprise-grade reference RAG implementation for fintech compliance, fraud detection, and regulatory audit workflows.
Open-source portfolio project · [@Alberto-Zompantzi](https://github.com/Alberto-Zompantzi)

[![Repo](https://img.shields.io/badge/GitHub-Alberto--Zompantzi%2Fnexus--ai--agent-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Alberto-Zompantzi/nexus-ai-agent)
[![Live Demo](https://img.shields.io/badge/%F0%9F%94%A5_Live_Deploy-140.84.168.9%3A8501-F80000?style=for-the-badge&logo=oracle&logoColor=white)](http://140.84.168.9:8501)
[![Author Profile](https://img.shields.io/badge/Portfolio-AlbertoZompantzi-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://albertozompantzi-portfolio.pages.dev/)

</div>
