"""Structured audit logging for FinShield AI query executions."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_AUDIT_LOG_PATH = PROJECT_ROOT / "logs" / "audit_execution.jsonl"


def _serialize_sources(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Ensure source metadata is JSON-serializable."""
    serialized: list[dict[str, Any]] = []
    for source in sources:
        serialized.append(
            {
                "source": source.get("source"),
                "file_type": source.get("file_type"),
                "category": source.get("category"),
                "page": source.get("page"),
                "section": source.get("section"),
                "transaction_id": source.get("transaction_id"),
                "risk_flag": source.get("risk_flag"),
                "risk_score": source.get("risk_score"),
                "channel": source.get("channel"),
                "country_origin": source.get("country_origin"),
            }
        )
    return serialized


def log_query_execution(
    user_query: str,
    llm_response: str,
    sources: list[dict[str, Any]],
    execution_time_ms: float,
    log_path: Path | None = None,
) -> dict[str, Any]:
    """Append a structured audit record to the JSONL execution log."""
    target_path = log_path or DEFAULT_AUDIT_LOG_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)

    latency_seconds = round(execution_time_ms / 1000.0, 4)
    retrieved_sources = _serialize_sources(sources)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_query": user_query,
        "query": user_query,
        "retrieved_sources": retrieved_sources,
        "sources": retrieved_sources,
        "llm_response": llm_response,
        "response": llm_response,
        "execution_time_ms": round(execution_time_ms, 2),
        "latency_seconds": latency_seconds,
    }

    with target_path.open("a", encoding="utf-8") as audit_file:
        audit_file.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record


def read_recent_audit_logs(limit: int = 20, log_path: Path | None = None) -> list[dict[str, Any]]:
    """Read the most recent audit log entries."""
    target_path = log_path or DEFAULT_AUDIT_LOG_PATH
    if not target_path.exists():
        return []

    lines = target_path.read_text(encoding="utf-8").splitlines()
    recent_lines = lines[-limit:]
    logs: list[dict[str, Any]] = []
    for line in recent_lines:
        if line.strip():
            logs.append(json.loads(line))
    return logs
