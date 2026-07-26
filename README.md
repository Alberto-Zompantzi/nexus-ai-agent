<div align="center">

# 🔒 FinShield AI
### **Enterprise RAG Agent para Cumplimiento PLD/KYC, Detección de Fraude y Auditoría Regulatoria**

**Motor de Búsqueda RAG sobre documentación institucional fintech + Transacciones sospechosas + API de riesgo. Respuestas auditables en español con citas fuente exactas.**

---

<div>
  <a href="http://140.84.168.9:8501">
    <img src="https://img.shields.io/badge/%F0%9F%94%A5%20LIVE%20DEMO-OCI%20Oracle%20Cloud-blue?style=for-the-badge&logo=oracle&logoColor=white" alt="Live Demo OCI" height="28">
  </a>
  &nbsp;&nbsp;
  <a href="http://140.84.168.9:8501/_stcore/health">
    <img src="https://img.shields.io/badge/Health-🟢%20online-success?style=for-the-badge" alt="Health" height="28">
  </a>
</div>

<br>

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-multi--stage-blue?logo=docker)
![LangChain](https://img.shields.io/badge/🦜%20LangChain-LCEL-00aa44?logo=langchain)
![FAISS](https://img.shields.io/badge/Vector%20Store-FAISS%20(CPU)-fb4c00)
![Google Gemini](https://img.shields.io/badge/LLM-Google%20Gemini%202.5%20Flash-blueviolet?logo=googlegemini&logoColor=white)
![Streamlit](https://img.shields.io/badge/GUI-Streamlit-FF4B4B?logo=streamlit)
![OCI](https://img.shields.io/badge/Deploy-Oracle%20Cloud%20Infrastructure-red?logo=oracle)
![GitHub commits](https://img.shields.io/github/last-commit/Alberto-Zompantzi/nexus-ai-agent?label=Último%20commit)

</div>

---

## 🚀 LIVE DEMO (Oracle Cloud)

> **URL pública:** **[http://140.84.168.9:8501](http://140.84.168.9:8501)**
>
> La demo corre sobre Docker multi-stage con usuario no-root (`appuser`, UID 1001) en un Compute Shape E4 de OCI. Índice FAISS persistido en named volume, trazabilidad de todas las consultas en JSONL audit.

---

## 📸 Evidencia Visual del Despliegue en Oracle Cloud Infrastructure (OCI)

La aplicación se encuentra **100% operativa** sobre un Compute Shape `VM.Standard.E4.Flex` de OCI (Ubuntu 24.04 · IP pública **140.84.168.9** · Docker multi-stage con usuario no-root).

| Vista previa general de la interfaz |
|---|
| ![Vista principal FinShield AI en OCI](docs/screenshots/oci_deploy_main_view.png) |
| Sidebar de **Configuración** (selector LLM, estado Vector store, botón Re-indexar, lista de documentos fuente) + pestaña **💬 Chat** lista para recibir consultas. |

| Respuesta RAG con citación de fuentes |
|---|
| ![Chat con respuesta y fuentes recuperadas](docs/screenshots/oci_deploy_chat_response.png) |
| **Pregunta de ejemplo respondida:** El agente cita `pld_compliance_policy.pdf (página 1)` y `pld_compliance_policy.md (sección 3 · Artículo 7)` con el valor exacto del umbral de efectivo ($500,000 MXN), recuperando 8 chunks top-k de FAISS. Tiempo promedio ~2.8s. |

| Pestaña de Auditoría JSONL (Append-Only) |
|---|
| ![Pestaña Auditoría mostrando registros JSON](docs/screenshots/oci_deploy_audit_tab.png) |
| Últimos 25 registros persistidos en `logs/audit_execution.jsonl` vía bind mount. Cada traza incluye: `timestamp UTC`, `user_query`, `retrieved_sources[]`, `llm_response`, `execution_time_ms`. Cumplimiento Art. 18 (retención 7 años). |

---

## ✨ Características Clave (de un vistazo)

| 🧩 **Ingesta Multi-formato** | 🧠 **RAG Grounded con Gemini** | 🛡️ **Auditoría Inmutable** |
|---|---|---|
| PDF institucional · Markdown · CSV transacciones · JSON OpenAPI | Embeddings **`models/gemini-embedding-001`** + LLM **`gemini-2.5-flash`** por LangChain LCEL | Cada consulta → JSON Lines append-only en `logs/audit_execution.jsonl` |
| Chunking RecursiveCharacter (800 / 150 overlap) | Retriever **k=8** + citas fuente exactas (página, sección, transaction_id) | Registros con latencia, fuentes usadas y respuesta final |
| Detección de secciones `#` en Markdown, parseo custom de API JSON | Respuestas **solo en español**, fallback claro si el contexto no responde | Listo para revisiones CNBV / UIF / cumplimiento |

| 🔍 **Vector Store Estable** | 🐳 **Docker Producción** | 🎛️ **GUI Streamlit** |
|---|---|---|
| **FAISS-CPU** (sin SQLite, sin locks, sin tabla `tenants`) | Multi-stage build · usuario no-root configurable (`HOST_UID/HOST_GID`) | 2 tabs: **Chat** + **Auditoría** + botón Re-indexar |
| Persiste 2 archivos: `index.faiss` + `index.pkl` | Named volume `finshield_vectorized` (no bind mount para el índice) | Estado RAG visible: **Pendiente** / **Indexado** |

---

## 🧩 Arquitectura (Flujo de Datos)

```
┌──────────────────────────────────────────────────────────────────────────┐
│  🎛️  Streamlit UI (src/ui/app.py)  ·  Sidebar  ·  Chat Tab  ·  Audit Tab │
│      selector LLM · botón Re-indexar · estado (Pendiente / Indexado)     │
└─────────────────────────────────────────┬────────────────────────────────┘
                                          │
                                          ▼
┌──────────────────────────────────────────────────────────────────────────┐
│  ⚙️  RAG Engine (src/core/rag_engine.py) — LangChain LCEL                │
│   ┌──────────────┐    ┌────────────────────┐    ┌────────────────────┐   │
│   │ FAISS (k=8)  │───▶│ Prompt System RAG  │───▶│  Gemini 2.5 Flash  │   │
│   │  (Retriever) │    │   (Solo Español)   │    │  + StrOutputParser │   │
│   └───────┬──────┘    └────────────────────┘    └──────────┬─────────┘   │
│           │  index.faiss / index.pkl                       │             │
│           └───────────────────────────────┐                ▼             │
└───────────────────────────────────────────┼──────────────────────────────┘
                                            │   audit_record
                                            ▼
┌───────────────────────┐  write  ┌────────────────────────────────────────┐
│  Ingester             │────────▶│  Audit Logger JSONL                    │
│  (src/core/ingester)  │         │  logs/audit_execution.jsonl (append)   │
└───────────┬───────────┘         └────────────────────────────────────────┘
            │ PyPDF / CSVLoader / TextLoader / JSON custom parser
            ▼
     data/raw/  (documentos fuente versionados)
```

> **Por qué FAISS y NO ChromaDB:** Chroma ≥ 0.5 sufre errores recurrentes `no such table: tenants` y `attempt to write a readonly database` en volúmenes Docker (bind / named) a causa de su diseño de SQLite de doble handle. FAISS escribe solo 2 archivos planos y elimina la clase completa de bugs de lock/schema.

---

## 📊 Resumen Técnico (High-Impact)

| Capa | Implementación Actual |
|---|---|
| Ingesta | `PDF · CSV · JSON · Markdown` → RecursiveCharacter 800 / 150 |
| Embeddings | Google `models/gemini-embedding-001` batch 8 |
| LLM | `gemini-2.5-flash` temperatura 0.1 (LangChain LCEL) |
| Retrieval | FAISS (CPU) top-**k=8** |
| Persistencia | `data/vectorized/` → `index.faiss` + `index.pkl` (named volume Docker) |
| Interfaz | Streamlit multi-tab: **Chat** + **Auditoría** (últimos 25 registros) |
| Auditoría | JSON Lines append-only `logs/audit_execution.jsonl` + bind mount |
| Contenedor | Dockerfile multi-stage · user `appuser` (ARG UID/GID) · healthcheck |
| Orquestación | `docker-compose.yml` · `HOST_UID` + `HOST_GID` + named volume |
| Despliegue | **Oracle Cloud Infrastructure (OCI) 140.84.168.9:8501** |

---

## 📁 Estructura del Proyecto

```
nexus-ai-agent/
├── data/
│   ├── raw/                         ← 4 documentos demo (PDF/MD/CSV/JSON)
│   │   ├── pld_compliance_policy.pdf
│   │   ├── pld_compliance_policy.md
│   │   ├── suspicious_transactions_2026.csv
│   │   └── fraud_api_spec.json
│   └── vectorized/                  ← FAISS (index.faiss + index.pkl) · gitignored
├── logs/
│   └── audit_execution.jsonl        ← Trazabilidad RAG (1 línea = 1 consulta)
├── scripts/
│   └── generate_pld_pdf.py          ← Generador PDF PLD demo (opcional)
├── src/
│   ├── core/
│   │   ├── ingester.py              ← Loaders + splitters multi-formato
│   │   ├── rag_engine.py            ← FAISS + Gemini 2.5 + LCEL + logging
│   │   └── logger.py                ← JSONL audit / read_recent helper
│   └── ui/
│       └── app.py                   ← Streamlit: Sidebar · Chat Tab · Audit Tab
├── Dockerfile                       ← Multi-stage (builder / runtime) · ARG UID/GID
├── docker-compose.yml               ← Named volume finshield_vectorized · HOST_UID
├── requirements.txt                 ← langchain · faiss-cpu · streamlit · google-genai
├── .env.example                     ← GOOGLE_API_KEY=your_key_here
└── README.md
```

---

## ⚡ Quick Start · 1 Comando (Docker)

**Único prerequisito:** Docker + Docker Compose instalado.

```bash
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git
cd nexus-ai-agent
cp .env.example .env
# 👉 Edita .env y pega tu GOOGLE_API_KEY (https://aistudio.google.com/apikey)

HOST_UID=$(id -u) HOST_GID=$(id -g) docker compose up --build -d
```

Abre → **http://localhost:8501**

> - La primera consulta **auto-indexa** los 4 documentos de `data/raw/` (~80 chunks).
> - Usa el botón **Re-indexar Documentos** del sidebar si cambias los PDFs/CSVs.
> - Health: `curl http://localhost:8501/_stcore/health`

### Volúmenes persistentes Docker

| Volume / Mount | Path dentro del contenedor | Propósito |
|---|---|---|
| Named: `finshield_vectorized` | `/app/data/vectorized` | **Índice FAISS** (evita SQLite readonly) |
| Bind: `./data/raw` | `/app/data/raw` (read-only) | Documentos fuente |
| Bind: `./logs` | `/app/logs` | Auditoría JSONL (persistente en host) |

---

## 🧑‍💻 Instalación Local (sin Docker)

```bash
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git
cd nexus-ai-agent
cp .env.example .env   # set GOOGLE_API_KEY

python -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt

PYTHONPATH=. streamlit run src/ui/app.py
# → http://localhost:8501
```

---

## ☁️ Despliegue en Oracle Cloud Infrastructure (OCI) — Pasos Exactos

> **Host de producción ya desplegado:**
> Compute Shape `VM.Standard.E4.Flex` (2 OCPU · 8 GB RAM) · Ubuntu 24.04 · **IP pública 140.84.168.9** · Ingress rule TCP 8501.

```bash
# 1. Conectarse a la instancia
ssh -i ~/.ssh/oci_key ubuntu@140.84.168.9

# 2. Docker & compose (si no están)
sudo apt update && sudo apt install -y docker.io docker-compose-v2 git
sudo usermod -aG docker $USER && newgrp docker

# 3. Deploy del código (usuario ubuntu UID=1001 ≠ default 1000)
git clone https://github.com/Alberto-Zompantzi/nexus-ai-agent.git finshield-ai
cd finshield-ai
cp .env.example .env && nano .env   # GOOGLE_API_KEY=xxx

# ⚠️ OJO: ubuntu en OCI es UID 1001 — pasarlo como build-arg y runtime user
HOST_UID=1001 HOST_GID=1001 docker compose build --no-cache
HOST_UID=1001 HOST_GID=1001 docker compose up -d

# 4. Health check + tail logs
curl -sSf http://localhost:8501/_stcore/health   # → "ok"
docker compose logs -f --tail=50
```

### Seguridad recomendada en producción
- Guarda `GOOGLE_API_KEY` en **OCI Vault** y bórrala del `.env`; inyéctala como env var.
- Crea **OCI Load Balancer** con certificado TLS (Let's Encrypt) delante del puerto 8501.
- Restringe el ingress 8501 a tu IP corporativa o VPN.
- Activa **OCI Logging** para stdout de contenedores + integración de `audit_execution.jsonl`.

---

## 🎯 Preguntas de Demo (Pégualas en el Chat)

| # | Pregunta | Fuente que cita |
|---|---|---|
| 1 | *¿Cuál es el umbral de revisión obligatoria para operaciones en efectivo según la política PLD?* | PDF pld_compliance_policy |
| 2 | *¿Qué transacciones con risk_flag CRITICAL están asociadas a estructuración (smurfing)?* | CSV suspicious_transactions |
| 3 | *¿Qué respuesta HTTP 200 devuelve el endpoint POST /fraud/score de la API de fraude cuando el risk_score es 88? (incluye decision, rules_triggered y transaction_id)* | JSON fraud_api_spec |
| 4 | *Según la política institucional, ¿cuántos años se conservan los expedientes KYC?* | MD / PDF policy |
| 5 | *Enumera los 3 criterios de escalamiento al Oficial de Cumplimiento.* | MD / PDF policy |

> **Respuesta esperada de FinShield:** siempre cita `source=...`, `page=N` y `section=...` con la política, o `transaction_id`, `channel`, `country_origin` cuando extrae del CSV.

---

## 💬 Ejemplos de Respuestas Generadas por el Agente

A continuación se muestran **respuestas reales y auditables** generadas por FinShield AI sobre el corpus documental. Cada ejemplo incluye la **Pregunta**, la **Respuesta del agente** y la **Citación de fuentes** con metadata de localización.

### ✅ Ejemplo 1 — Consulta sobre umbral PLD (PDF + Markdown)

> **❓ Pregunta:**
> *¿Cuál es el umbral de revisión obligatoria para operaciones en efectivo según la política PLD?*

> **🤖 Respuesta del Agente RAG:**
>
> Las operaciones en efectivo iguales o superiores a **$500,000 MXN** en una sola operación o en operaciones relacionadas en 24 horas requieren revisión obligatoria del área de Monitoreo Transaccional.
>
> **Citación de fuentes exactas:**
> - `pld_compliance_policy.pdf` — **página 1**
> - `pld_compliance_policy.md` — **sección § 3. Umbrales de Reporte y Alertas Internas** · **Artículo 7**
>
> *Tiempo de ejecución: ~2.850 ms · 8 chunks recuperados por FAISS (k=8)*

---

### ✅ Ejemplo 2 — Consulta sobre retención documental KYC (Markdown + PDF)

> **❓ Pregunta:**
> *Según la política institucional, ¿cuántos años se conservan los expedientes KYC?*

> **🤖 Respuesta del Agente RAG:**
>
> Los expedientes KYC, evidencia de operaciones, alertas, dictámenes y reportes a autoridades se conservarán por un mínimo de **5 años** contados a partir del cierre de la relación comercial o de la operación reportada.
>
> **Citación de fuentes exactas:**
> - `pld_compliance_policy.md` — **sección § 6. Retención Documental y Trazabilidad** · **Artículo 17**
> - `pld_compliance_policy.pdf` — **página 3**
>
> *Nota: Los logs de auditoría JSONL del agente sí retienen 7 años (Artículo 18) para fines CNBV/UIF.*

---

### ✅ Ejemplo 3 — Consulta sobre transacciones sospechosas (CSV)

> **❓ Pregunta:**
> *¿Qué transacciones con risk_flag CRITICAL están asociadas a estructuración (smurfing)?*

> **🤖 Respuesta del Agente RAG:**
>
> La transacción con estructuración confirmada y clasificación CRITICAL es:
> - **`TXN-2026-00010`** — Cuenta ACC-55001, canal BRANCH, país MX, risk_score 88.
> - Motivo: 3 depósitos bajo umbral del Art. 7 (99,000 + 99,500 + 99,800 MXN) en menos de 2h, suma 298,300 MXN superando el umbral de estructuración de $300,000 MXN del Artículo 9.
>
> **Citación de fuentes exactas:**
> - `suspicious_transactions_2026.csv` — `transaction_id=TXN-2026-00010` · `risk_flag=CRITICAL` · `risk_score=88` · `channel=BRANCH` · `country_origin=MX`

---

### ✅ Ejemplo 4 — Respuesta cuando la información no está en el corpus (Fallback)

> **❓ Pregunta:**
> *¿Cuales son los 3 pilares basicos de la politica KYC?*

> **🤖 Respuesta del Agente RAG:**
>
> `No se encontró información en los documentos institucionales.`
>
> Comentario de comportamiento: la política enumera requisitos (Art 3-6) pero no utiliza la redacción "3 pilares". El agente se adhiere estrictamente al **SYSTEM_PROMPT Regla 5** y devuelve el fallback exacto en lugar de inventar (hallucinate) 3 pilares.

---

## 📜 Auditoría (Append-Only JSONL)

Cada consulta ejecutada por FinShield AI escribe una línea en `logs/audit_execution.jsonl`:

```json
{
  "timestamp": "2026-07-26T01:03:13.810179+00:00",
  "user_query": "Cuales son los 3 pilares basicos de la politica KYC?",
  "retrieved_sources": [
    {"source": "pld_compliance_policy.md", "file_type": "markdown", "category": "compliance_policy",
     "section": "Política Institucional de Prevención de Lavado de Dinero y Financiamiento al Terrorismo (PLD/FT)"},
    {"source": "pld_compliance_policy.pdf", "file_type": "pdf", "page": 1, "category": "compliance_policy"},
    {"source": "pld_compliance_policy.pdf", "file_type": "pdf", "page": 2, "category": "compliance_policy"}
  ],
  "llm_response": "No se encontró información en los documentos institucionales.",
  "execution_time_ms": 3004.39,
  "latency_seconds": 3.0044
}
```

> ✅ Pestaña **Auditoría** de la GUI lee los últimos **25 registros** con `read_recent_audit_logs(limit=25)` y muestra cada traza completa en un `st.json` expandible.

---

## 🛠️ Tech Stack Actualizado

| Capa | Librería |
|---|---|
| Runtime | **Python 3.11** |
| Orquestación RAG | `langchain` · `langchain-community` · **LCEL** |
| Embeddings & LLM | `langchain-google-genai` → `gemini-embedding-001` + `gemini-2.5-flash` |
| Splitters | `langchain-text-splitters` |
| **Vector Store** | **`faiss-cpu>=1.8`** (sin Chroma, sin SQLite) |
| Loaders | `PyPDFLoader` · `CSVLoader` · `TextLoader` · JSON custom |
| UI | `streamlit>=1.32` |
| Contenedores | Docker multi-stage · Docker Compose |
| Cloud | **Oracle Cloud Infrastructure (Compute + Block Volume)** |

---

## 🤔 FAQ

**¿Por qué se cambió de ChromaDB a FAISS?**
> Tras 4 intentos con versiones 1.5.9, 0.6.1, 0.4.24 y 0.5.x, Chroma repetía `no such table: tenants` (schema a medias por `chroma.sqlite3` de 0 bytes) y `attempt to write a readonly database` (lock dual-handle sysdb en volúmenes montados). **FAISS = 2 archivos planos, cero dependencia de SQLite, cero locks. 100% estable.**

**¿Cómo reindexo todos los documentos después de cambiar `data/raw/`?**
> Botón **Re-indexar Documentos** en el sidebar de la GUI → llama `index_documents(reset=True)` → limpia el directorio vectorizado sin `rmdir` (seguro para named volumes), reingesta 4 docs y guarda el nuevo índice FAISS.

**¿Puedo usar otro modelo de Gemini?**
> Sí. El sidebar de la GUI permite cambiar al momento entre `gemini-2.0-flash`, `gemini-2.5-flash` y `gemini-2.5-flash-lite`. El engine instancia `ChatGoogleGenerativeAI(model=...)` dinámicamente.

---

## 🛤️ Roadmap

- [ ] Autenticación Streamlit (OAuth Google / SSO corporativo)
- [ ] Guardar sesiones chat por usuario (st.session_state persistida)
- [ ] Scheduler cron re-indexación nocturna con watcher de `data/raw/`
- [ ] Panel de métricas (latencia P50/P95, top fuentes recuperadas) → Grafana / OCI Dashboards
- [ ] Re-ranker cross-encoder para mejorar precisión antes del LLM

---

<div align="center">

## 👨‍💻 Autor

**FinShield AI** — Proyecto enterprise RAG de referencia para fintech y compliance.
Código open-source portafolio · [@Alberto-Zompantzi](https://github.com/Alberto-Zompantzi)

[![Repo](https://img.shields.io/badge/GitHub-Alberto--Zompantzi%2Fnexus--ai--agent-lightgrey?logo=github)](https://github.com/Alberto-Zompantzi/nexus-ai-agent)
[![Live Demo](https://img.shields.io/badge/🔒_Live-140.84.168.9%3A8501-blue?logo=cloudflarepages)](http://140.84.168.9:8501)

</div>
