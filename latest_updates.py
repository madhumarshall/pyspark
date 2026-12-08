"""Bounded, dependency-free checks of official academy reference pages."""
from __future__ import annotations

import json
import os
import ssl
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ACADEMY = "pyspark-engineering-manual"
SOURCE_METADATA = (
    {
        "id": "spark-releases",
        "title": "Apache Spark releases",
        "url": "https://spark.apache.org/releases/",
        "why": "Spark and PySpark compatibility, APIs, and runtime behavior vary by release line.",
        "learn_next": "Match the cluster Spark, Python, Java, and PySpark versions before adopting a changed API.",
    },
    {
        "id": "spark-docs",
        "title": "Apache Spark documentation",
        "url": "https://spark.apache.org/docs/latest/",
        "why": "Execution, SQL, Structured Streaming, and MLlib guidance is authoritative at the installed Spark version.",
        "learn_next": "Compare DataFrame, SQL, AQE, and streaming examples with the documentation for the deployed release.",
    },
    {
        "id": "pyspark-api",
        "title": "PySpark API reference",
        "url": "https://spark.apache.org/docs/latest/api/python/",
        "why": "Python signatures and runtime requirements can change independently of conceptual Spark knowledge.",
        "learn_next": "Verify DataFrame, Column, Streaming, and Spark Connect methods against the exact runtime API reference.",
    },
    {
        "id": "spark-connect",
        "title": "Spark Connect documentation",
        "url": "https://spark.apache.org/docs/latest/spark-connect-overview.html",
        "why": "Client-server Spark changes how plans execute and which APIs and connectors are available.",
        "learn_next": "Review architecture, supported languages, and deployment constraints before moving to Spark Connect.",
    },
)
MAX_SOURCES = 4
MAX_BYTES = 128 * 1024
USER_AGENT = "LatestUpdatesAcademy/1.0 (+local learning tool)"


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._capture: str | None = None
        self._buffer: list[str] = []
        self.title = ""
        self.description = ""
        self.heading = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag in {"title", "h1"}:
            self._capture = tag
            self._buffer = []
        elif tag == "meta":
            name = (attributes.get("name") or attributes.get("property") or "").lower()
            if name in {"description", "og:description"} and not self.description:
                self.description = _clean(attributes.get("content") or "")

    def handle_data(self, data: str) -> None:
        if self._capture:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self._capture == tag:
            value = _clean(" ".join(self._buffer))
            if tag == "title" and value and not self.title:
                self.title = value
            elif tag == "h1" and value and not self.heading:
                self.heading = value
            self._capture = None
            self._buffer = []


def _clean(value: str, limit: int = 320) -> str:
    return " ".join(value.split())[:limit]


def _checked_at() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _cache_file(cache_path: str | Path | None = None) -> Path:
    if cache_path is not None:
        return Path(cache_path)
    override = os.environ.get("LATEST_UPDATES_CACHE")
    if override:
        return Path(override)
    base = (
        Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        if os.name == "nt"
        else Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    )
    return base / ACADEMY / "latest-updates.json"


def _load_cache(path: Path) -> dict[str, dict[str, Any]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(payload, dict) and isinstance(payload.get("updates"), list):
            return {
                str(item["id"]): item
                for item in payload["updates"]
                if isinstance(item, dict) and item.get("id")
            }
    except (OSError, ValueError, TypeError):
        pass
    return {}


def _save_cache(path: Path, payload: dict[str, Any]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def _fetch(source: dict[str, str], timeout: float) -> tuple[str, str]:
    request = Request(source["url"], headers={"User-Agent": USER_AGENT})
    context = ssl.create_default_context()
    with urlopen(request, timeout=timeout, context=context) as response:
        final_url = response.geturl()
        content_type = response.headers.get_content_type()
        if content_type not in {"text/html", "application/xhtml+xml"}:
            raise ValueError(f"unexpected content type: {content_type}")
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("official page exceeded the bounded response limit")
        charset = response.headers.get_content_charset() or "utf-8"
    parser = _PageParser()
    parser.feed(body.decode(charset, errors="replace"))
    title = parser.title or parser.heading or source["title"]
    detail = parser.description or f"Official page title: {title}"
    return _clean(detail, 500), final_url


def check_latest_updates(
    *,
    cache_path: str | Path | None = None,
    timeout: float = 4.0,
    offline: bool = False,
    fetcher: Callable[[dict[str, str], float], tuple[str, str]] | None = None,
) -> dict[str, Any]:
    checked_at = _checked_at()
    path = _cache_file(cache_path)
    cached = _load_cache(path)
    updates: list[dict[str, Any]] = []
    for source in SOURCE_METADATA[:MAX_SOURCES]:
        base = {
            **source,
            "checked_at": checked_at,
            "what_changed": "Not verified online; no release or feature claim is being made.",
        }
        previous = cached.get(source["id"])
        if offline:
            error = "Network check disabled."
        else:
            try:
                detail, final_url = (fetcher or _fetch)(source, timeout)
                online = {
                    **base,
                    "url": final_url,
                    "status": "online",
                    "fetched_at": checked_at,
                    "evidence": detail,
                    "what_changed": f"Official page is reachable: {detail}",
                }
                updates.append(online)
                continue
            except (
                HTTPError,
                URLError,
                TimeoutError,
                OSError,
                ValueError,
                LookupError,
                UnicodeError,
                ssl.SSLError,
            ) as exc:
                error = f"{type(exc).__name__}: {exc}"
        if previous and previous.get("fetched_at"):
            updates.append(
                {
                    **base,
                    "url": previous.get("url", source["url"]),
                    "status": "cached",
                    "fetched_at": previous["fetched_at"],
                    "evidence": previous.get("evidence", "Previously fetched official page."),
                    "what_changed": "Using the last successfully fetched official-page metadata; live changes were not rechecked.",
                    "fallback_reason": error,
                }
            )
        else:
            updates.append(
                {
                    **base,
                    "status": "local",
                    "fetched_at": None,
                    "evidence": "Local academy metadata references this official source, but does not claim a current release or feature.",
                    "fallback_reason": error,
                }
            )
    all_online = all(item["status"] == "online" for item in updates)
    result = {
        "academy": ACADEMY,
        "checked_at": checked_at,
        "status": "online" if all_online else "fallback",
        "label": "Online check" if all_online else "Fallback: cached/local metadata",
        "sources_checked": len(updates),
        "cache_file": str(path),
        "updates": updates,
    }
    _save_cache(path, result)
    return result


def format_latest_updates(result: dict[str, Any]) -> str:
    lines = [
        "",
        "LATEST UPDATES",
        f"{result['label']} — checked {result['checked_at']}",
        "These checks report official-page metadata only; verify exact target versions before use.",
    ]
    for item in result["updates"]:
        lines.extend(
            [
                "",
                f"[{item['status'].upper()}] {item['title']}",
                f"What changed: {item['what_changed']}",
                f"Why it matters: {item['why']}",
                f"Learn next: {item['learn_next']}",
                f"Source: {item['url']}",
            ]
        )
    return "\n".join(lines)
