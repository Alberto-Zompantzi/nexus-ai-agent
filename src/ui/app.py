"""FinShield AI Streamlit application."""

from __future__ import annotations

import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from src.core.logger import read_recent_audit_logs
from src.core.rag_engine import FinShieldRAGEngine, LLM_MODEL

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

AVAILABLE_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

st.set_page_config(
    page_title="FinShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "selected_model" not in st.session_state:
        st.session_state.selected_model = LLM_MODEL
    if "engine" not in st.session_state:
        st.session_state.engine = None
    if "engine_model" not in st.session_state:
        st.session_state.engine_model = None


def _get_engine(model_name: str) -> FinShieldRAGEngine | None:
    """Return a cached RAG engine or create a new one for the selected model."""
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key or api_key == "your_gemini_api_key_here":
        return None

    if st.session_state.engine is None or st.session_state.engine_model != model_name:
        st.session_state.engine = FinShieldRAGEngine(llm_model=model_name)
        st.session_state.engine_model = model_name

    return st.session_state.engine


def _render_source_metadata(source: dict) -> str:
    parts = [source.get("source", "unknown")]
    if source.get("page"):
        parts.append(f"p. {source['page']}")
    if source.get("section"):
        parts.append(f"§ {source['section'][:50]}")
    if source.get("category"):
        parts.append(f"[{source['category']}]")
    txn_tags = []
    if source.get("transaction_id"):
        txn_tags.append(str(source["transaction_id"]))
    if source.get("risk_flag"):
        txn_tags.append(str(source["risk_flag"]))
    if source.get("risk_score") is not None:
        txn_tags.append(f"score {source['risk_score']}")
    if source.get("channel"):
        txn_tags.append(str(source["channel"]))
    if source.get("country_origin"):
        txn_tags.append(str(source["country_origin"]))
    if txn_tags:
        parts.append("(" + " · ".join(txn_tags) + ")")
    return " — ".join(parts)


def _render_chat_tab(engine: FinShieldRAGEngine) -> None:
    st.subheader("Consulta de Cumplimiento")
    st.caption(
        "Agente RAG para políticas PLD/FT, transacciones sospechosas y especificaciones de fraude."
    )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant" and message.get("sources"):
                with st.expander("📎 Fuentes recuperadas"):
                    for source in message["sources"]:
                        st.markdown(f"- {_render_source_metadata(source)}")
                    for chunk in message.get("retrieved_chunks", []):
                        metadata = chunk.get("metadata", {})
                        header = _render_source_metadata(metadata)
                        st.markdown(f"**{header}**")
                        st.code(chunk.get("content", "")[:600], language="text")

    prompt = st.chat_input("Escribe tu pregunta sobre cumplimiento, fraude o transacciones...")
    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analizando documentos institucionales..."):
            try:
                result = engine.query(prompt)
                answer = result["answer"]
                st.markdown(answer)

                sources = result.get("sources", [])
                retrieved_chunks = result.get("retrieved_chunks", [])
                if sources:
                    with st.expander("📎 Fuentes recuperadas"):
                        for source in sources:
                            st.markdown(f"- {_render_source_metadata(source)}")
                        for chunk in retrieved_chunks:
                            metadata = chunk.get("metadata", {})
                            header = _render_source_metadata(metadata)
                            st.markdown(f"**{header}**")
                            st.code(chunk.get("content", "")[:600], language="text")

                st.caption(f"Tiempo de ejecución: {result.get('execution_time_ms', 0):.0f} ms")

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "retrieved_chunks": retrieved_chunks,
                    }
                )
            except Exception as exc:
                error_msg = f"Error al procesar la consulta: {exc}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})


def _render_audit_tab() -> None:
    st.subheader("Registro de Auditoría")
    st.caption("Últimas ejecuciones registradas en `logs/audit_execution.jsonl`")

    logs = read_recent_audit_logs(limit=25)
    if not logs:
        st.info("No hay registros de auditoría todavía. Realiza una consulta en la pestaña Chat.")
        return

    for entry in reversed(logs):
        with st.expander(
            f"{entry.get('timestamp', 'N/A')} — {entry.get('user_query', '')[:80]}"
        ):
            st.json(entry)


def main() -> None:
    _init_session_state()

    st.title("🛡️ FinShield AI")
    st.markdown("**Agente de IA para Fintech, Riesgo y Cumplimiento Regulatorio**")

    with st.sidebar:
        st.header("Configuración")
        selected_model = st.selectbox(
            "Modelo LLM",
            options=AVAILABLE_MODELS,
            index=AVAILABLE_MODELS.index(st.session_state.selected_model)
            if st.session_state.selected_model in AVAILABLE_MODELS
            else 0,
        )
        st.session_state.selected_model = selected_model

        api_key = os.getenv("GOOGLE_API_KEY", "")
        if not api_key or api_key == "your_gemini_api_key_here":
            st.error("GOOGLE_API_KEY no configurada. Copia `.env.example` a `.env`.")
            engine = None
        else:
            engine = _get_engine(selected_model)

        if engine is not None:
            indexed = engine.is_indexed()
            if indexed:
                st.success("Vector store: indexado")
            else:
                st.warning("Vector store: pendiente de indexación")

            if st.button("Re-indexar Documentos", use_container_width=True):
                with st.spinner("Indexando documentos..."):
                    count = engine.index_documents(reset=True)
                    engine._chain = None
                    st.success(f"Indexación completada: {count} chunks.")
                    st.rerun()

        st.divider()
        st.markdown("**Documentos fuente**")
        st.markdown("- Política PLD/KYC (PDF/MD)")
        st.markdown("- Transacciones sospechosas (CSV)")
        st.markdown("- API de fraude (JSON)")

    chat_tab, audit_tab = st.tabs(["💬 Chat", "📋 Auditoría"])

    with chat_tab:
        if engine is None:
            st.info("Configura tu `GOOGLE_API_KEY` en `.env` para habilitar el agente.")
        else:
            _render_chat_tab(engine)

    with audit_tab:
        _render_audit_tab()


if __name__ == "__main__":
    main()
