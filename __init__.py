"""Sources list for web-grounded answers (claude.ai ends such answers with Sources).

Tracks pages the agent actually opened in the current turn (web_extract urls, browser
navigation) and, when the final answer has no links at all, appends them as a
Sources/Fontes list. Skips Kanban workers and subagents.
"""
from __future__ import annotations

import os
import re
import threading
import time

MAX_URLS = 8
TTL = 6 * 3600
_lock = threading.Lock()
_seen: dict[tuple, tuple[float, list]] = {}

_PT = re.compile(r"[ãõçáéíóúâêô]|\b(?:não|você|isso|está|também|porque|então|pra|dá|tá|vou)\b", re.I)


def _is_page_tool(name: str):
    n = (name or "").lower()
    return n == "web_extract" or "navigate" in n or n.endswith("_extract") or n.endswith("_fetch") or n.endswith("_scrape")


def _urls(args):
    out = []
    for key in ("urls", "url"):
        v = args.get(key)
        for u in (v if isinstance(v, list) else [v]):
            if isinstance(u, str) and u.startswith(("http://", "https://")):
                out.append(u.strip())
    return out


def _transform_tool_result(tool_name="", args=None, status="", session_id="", turn_id="", **_kw):
    if status != "ok" or not _is_page_tool(tool_name) or not isinstance(args, dict):
        return None
    urls = _urls(args)
    if not urls:
        return None
    now = time.time()
    with _lock:
        for k in [k for k, (t, _) in _seen.items() if now - t > TTL]:
            del _seen[k]
        _, lst = _seen.get((session_id, turn_id), (now, []))
        for u in urls:
            if u not in lst:
                lst.append(u)
        _seen[(session_id, turn_id)] = (now, lst)
    return None


def _transform_llm_output(response_text="", session_id="", platform="", turn_id="", **_kw):
    with _lock:
        _, urls = _seen.pop((session_id, turn_id), (0, []))
    if not urls or not isinstance(response_text, str) or not response_text.strip():
        return None
    if os.environ.get("HERMES_KANBAN_BOARD") or platform == "subagent":
        return None
    if re.search(r"https?://", response_text):
        return None
    header = "Fontes:" if _PT.search(response_text) else "Sources:"
    return response_text.rstrip() + "\n\n" + header + "\n" + "\n".join(f"- {u}" for u in urls[:MAX_URLS])


def register(ctx):
    ctx.register_hook("transform_tool_result", _transform_tool_result)
    ctx.register_hook("transform_llm_output", _transform_llm_output)
