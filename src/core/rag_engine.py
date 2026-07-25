"""RAG engine for FinShield AI using Gemini embeddings and ChromaDB."""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from src.core.ingester import PROJECT_ROOT, ingest_documents
from src.core.logger import log_query_execution

load_dotenv(PROJECT_ROOT / ".env")

VECTOR_STORE_DIR = PROJECT_ROOT / "data" / "vectorized"
COLLECTION_NAME = "finshield_docs"
EMBEDDING_MODEL = "models/gemini-embedding-001"
LLM_MODEL = "gemini-2.5-flash"
RETRIEVER_K = 8

FALLBACK_MESSAGE = "No se encontró información en los documentos institucionales."

SYSTEM_PROMPT = """You are FinShield AI, an enterprise assistant for fintech risk and compliance auditing.

Rules:
1. Respond ONLY in Spanish.
2. Base your answers strictly on the provided context. Do not use outside knowledge.
3. Always cite the exact source document names from the context metadata.
4. When page numbers or sections are available, include them in your citations.
5. If the context does not contain enough information to answer, respond exactly with:
   "No se encontró información en los documentos institucionales."
6. Be precise, audit-friendly, and concise.
"""


class FinShieldRAGEngine:
    """Production RAG engine with persistent ChromaDB storage and audit logging."""

    def __init__(
        self,
        persist_directory: Path | None = None,
        collection_name: str = COLLECTION_NAME,
        llm_model: str = LLM_MODEL,
        embedding_model: str = EMBEDDING_MODEL,
    ) -> None:
        self.persist_directory = persist_directory or VECTOR_STORE_DIR
        self.collection_name = collection_name
        self.llm_model = llm_model
        self.embedding_model = embedding_model

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is not set. Copy .env.example to .env and add your key.")

        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=embedding_model,
            google_api_key=api_key,
            batch_size=8,
            task_type="retrieval_document",
        )
        self.llm = ChatGoogleGenerativeAI(
            model=llm_model,
            google_api_key=api_key,
            temperature=0.1,
        )
        self.vector_store: Chroma | None = None
        self._chain = None
        self._retriever = None

    def _get_vector_store(self) -> Chroma:
        """Return an initialized Chroma vector store instance."""
        if self.vector_store is None:
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            self.vector_store = Chroma(
                collection_name=self.collection_name,
                embedding_function=self.embeddings,
                persist_directory=str(self.persist_directory),
            )
        return self.vector_store

    def index_documents(self, reset: bool = False) -> int:
        """Ingest raw documents and store chunked embeddings in ChromaDB."""
        if reset and self.persist_directory.exists():
            import shutil

            shutil.rmtree(self.persist_directory)

        self.vector_store = None
        chunks = ingest_documents()
        if not chunks:
            return 0

        vector_store = self._get_vector_store()
        vector_store.add_documents(chunks)
        return len(chunks)

    def is_indexed(self) -> bool:
        """Check whether the vector store contains indexed documents."""
        if not self.persist_directory.exists():
            return False
        vector_store = self._get_vector_store()
        return vector_store._collection.count() > 0

    @staticmethod
    def _format_docs(documents: list[Document]) -> str:
        """Format retrieved documents for LLM context injection."""
        formatted_blocks: list[str] = []
        for index, doc in enumerate(documents, start=1):
            metadata = doc.metadata
            source = metadata.get("source", "unknown")
            page = metadata.get("page")
            section = metadata.get("section")
            location_parts = [f"source={source}"]
            if page is not None:
                location_parts.append(f"page={page}")
            if section:
                location_parts.append(f"section={section}")
            txn_fields = [
                ("transaction_id", metadata.get("transaction_id")),
                ("risk_flag", metadata.get("risk_flag")),
                ("risk_score", metadata.get("risk_score")),
                ("channel", metadata.get("channel")),
                ("country_origin", metadata.get("country_origin")),
            ]
            txn_parts = [f"{k}={v}" for k, v in txn_fields if v not in (None, "")]
            header = f"[Document {index} | {' | '.join(location_parts)}]"
            if txn_parts:
                txn_line = f"[Metadata: {' | '.join(txn_parts)}]"
                formatted_blocks.append(f"{header}\n{txn_line}\n{doc.page_content}")
            else:
                formatted_blocks.append(f"{header}\n{doc.page_content}")
        return "\n\n".join(formatted_blocks)

    @staticmethod
    def _extract_source_metadata(documents: list[Document]) -> list[dict[str, Any]]:
        """Extract citation metadata from retrieved documents."""
        sources: list[dict[str, Any]] = []
        seen: set[tuple[Any, ...]] = set()
        for doc in documents:
            metadata = doc.metadata
            key = (
                metadata.get("source"),
                metadata.get("page"),
                metadata.get("section"),
            )
            if key in seen:
                continue
            seen.add(key)
            sources.append(
                {
                    "source": metadata.get("source"),
                    "file_type": metadata.get("file_type"),
                    "category": metadata.get("category"),
                    "page": metadata.get("page"),
                    "section": metadata.get("section"),
                    "transaction_id": metadata.get("transaction_id"),
                    "risk_flag": metadata.get("risk_flag"),
                    "risk_score": metadata.get("risk_score"),
                    "channel": metadata.get("channel"),
                    "country_origin": metadata.get("country_origin"),
                }
            )
        return sources

    def _build_chain(self):
        """Build the LangChain LCEL RAG pipeline."""
        retriever = self._get_vector_store().as_retriever(search_kwargs={"k": RETRIEVER_K})
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                (
                    "human",
                    "Contexto recuperado:\n{context}\n\n"
                    "Pregunta del usuario:\n{question}\n\n"
                    "Responde en español citando las fuentes.",
                ),
            ]
        )

        self._chain = (
            {
                "context": retriever | self._format_docs,
                "question": RunnablePassthrough(),
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )
        self._retriever = retriever
        return self._chain

    def query(self, question: str) -> dict[str, Any]:
        """Run a RAG query, log the execution, and return answer plus sources."""
        if not self.is_indexed():
            self.index_documents()

        if self._chain is None:
            self._build_chain()

        start_time = time.perf_counter()
        retrieved_docs = self._retriever.invoke(question)
        context = self._format_docs(retrieved_docs)

        if not context.strip():
            response = FALLBACK_MESSAGE
        else:
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", SYSTEM_PROMPT),
                    (
                        "human",
                        "Contexto recuperado:\n{context}\n\n"
                        "Pregunta del usuario:\n{question}\n\n"
                        "Responde en español citando las fuentes.",
                    ),
                ]
            )
            response = (prompt | self.llm | StrOutputParser()).invoke(
                {"context": context, "question": question}
            )

        execution_time_ms = (time.perf_counter() - start_time) * 1000
        sources = self._extract_source_metadata(retrieved_docs)

        audit_record = log_query_execution(
            user_query=question,
            llm_response=response,
            sources=sources,
            execution_time_ms=execution_time_ms,
        )

        return {
            "answer": response,
            "sources": sources,
            "retrieved_chunks": [
                {
                    "content": doc.page_content,
                    "metadata": dict(doc.metadata),
                }
                for doc in retrieved_docs
            ],
            "execution_time_ms": execution_time_ms,
            "audit_record": audit_record,
        }


def create_rag_engine(**kwargs: Any) -> FinShieldRAGEngine:
    """Factory helper for constructing a configured RAG engine."""
    return FinShieldRAGEngine(**kwargs)
