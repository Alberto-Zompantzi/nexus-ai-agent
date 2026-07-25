"""Document ingestion pipeline for FinShield AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from langchain_community.document_loaders import CSVLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

FILE_CATEGORY_MAP: dict[str, tuple[str, str]] = {
    "pld_compliance_policy.pdf": ("pdf", "compliance_policy"),
    "pld_compliance_policy.md": ("markdown", "compliance_policy"),
    "suspicious_transactions_2026.csv": ("csv", "transaction_logs"),
    "fraud_api_spec.json": ("json", "api_specification"),
}


def _resolve_category(filename: str) -> tuple[str, str]:
    """Return file type and business category for a raw data filename."""
    if filename in FILE_CATEGORY_MAP:
        return FILE_CATEGORY_MAP[filename]
    suffix = Path(filename).suffix.lower().lstrip(".")
    return suffix or "unknown", "general"


def _enrich_metadata(documents: Iterable[Document], filename: str) -> list[Document]:
    """Attach standard metadata fields to loaded documents."""
    file_type, category = _resolve_category(filename)
    enriched: list[Document] = []
    for doc in documents:
        metadata = dict(doc.metadata)
        metadata["source"] = filename
        metadata["file_type"] = file_type
        metadata["category"] = category
        if "page" in metadata:
            metadata["page"] = metadata["page"] + 1
        enriched.append(Document(page_content=doc.page_content, metadata=metadata))
    return enriched


def _load_pdf(file_path: Path) -> list[Document]:
    loader = PyPDFLoader(str(file_path))
    return _enrich_metadata(loader.load(), file_path.name)


def _load_csv(file_path: Path) -> list[Document]:
    loader = CSVLoader(
        file_path=str(file_path),
        encoding="utf-8",
        metadata_columns=[
            "transaction_id",
            "risk_flag",
            "risk_score",
            "channel",
            "country_origin",
        ],
    )
    return _enrich_metadata(loader.load(), file_path.name)


def _load_markdown(file_path: Path) -> list[Document]:
    loader = TextLoader(str(file_path), encoding="utf-8")
    documents = loader.load()
    for doc in documents:
        doc.metadata["section"] = _extract_markdown_section(doc.page_content)
    return _enrich_metadata(documents, file_path.name)


def _extract_markdown_section(content: str) -> str:
    """Extract the nearest markdown heading for section-level citations."""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            return stripped[3:].strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return "General"


def _load_json_api_spec(file_path: Path) -> list[Document]:
    """Parse OpenAPI-style JSON into retrievable document chunks."""
    payload = json.loads(file_path.read_text(encoding="utf-8"))
    file_type, category = _resolve_category(file_path.name)
    documents: list[Document] = []

    info_content = json.dumps(
        {
            "info": payload.get("info", {}),
            "servers": payload.get("servers", []),
            "x-compliance": payload.get("x-compliance", {}),
        },
        indent=2,
        ensure_ascii=False,
    )
    documents.append(
        Document(
            page_content=info_content,
            metadata={
                "source": file_path.name,
                "file_type": file_type,
                "category": category,
                "section": "info",
            },
        )
    )

    for route, route_spec in payload.get("paths", {}).items():
        section_content = json.dumps({route: route_spec}, indent=2, ensure_ascii=False)
        documents.append(
            Document(
                page_content=section_content,
                metadata={
                    "source": file_path.name,
                    "file_type": file_type,
                    "category": category,
                    "section": route,
                },
            )
        )

    schemas = payload.get("components", {}).get("schemas", {})
    if schemas:
        documents.append(
            Document(
                page_content=json.dumps({"schemas": schemas}, indent=2, ensure_ascii=False),
                metadata={
                    "source": file_path.name,
                    "file_type": file_type,
                    "category": category,
                    "section": "components.schemas",
                },
            )
        )

    return documents


def load_raw_documents(raw_dir: Path | None = None) -> list[Document]:
    """Load all supported documents from the raw data directory."""
    directory = raw_dir or RAW_DATA_DIR
    if not directory.exists():
        raise FileNotFoundError(f"Raw data directory not found: {directory}")

    documents: list[Document] = []
    loaders = {
        ".pdf": _load_pdf,
        ".csv": _load_csv,
        ".md": _load_markdown,
        ".json": _load_json_api_spec,
    }

    for file_path in sorted(directory.iterdir()):
        if not file_path.is_file():
            continue
        loader = loaders.get(file_path.suffix.lower())
        if loader is None:
            continue
        documents.extend(loader(file_path))

    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    """Split documents into overlapping chunks while preserving metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)


def ingest_documents(raw_dir: Path | None = None) -> list[Document]:
    """Load and chunk all raw documents for vector indexing."""
    documents = load_raw_documents(raw_dir)
    return split_documents(documents)
