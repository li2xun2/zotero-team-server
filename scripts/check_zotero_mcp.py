#!/usr/bin/env python3
"""Verify the local Zotero MCP setup used by this workflow.

Reads the local Zotero profile (never prints the token), then checks:
- Zotero /api/ reachability
- LLM-for-Zotero MCP initialize and tools/list
- required tools for the selected read-only/write mode
- expected Zotero plugins are active

Run with Zotero open.
"""

from __future__ import annotations

import argparse
import configparser
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

EXPECTED_PLUGINS = [
    "zotero-llm@github.com.yilewang",
    "Knowledge4Zotero@windingwind.com",
    "better-bibtex@iris-advies.com",
    "zoteropdftranslate@euclpts.com",
    "zoterostyle@polygon.org",
]
REQUIRED_READ_TOOLS = {
    "library_search",
    "paper_read",
    "literature_search",
}
REQUIRED_WRITE_TOOLS = {
    "library_import",
    "library_update",
    "note_write",
}
TOKEN_PREF = "extensions.zotero.llmforzotero.codexZoteroMcpBearerToken"
GROUPS_PREF = "extensions.zotero.llmforzotero.mcpToolGroups"
PORT_PREF = "extensions.zotero.httpServer.port"


def find_default_prefs() -> pathlib.Path:
    appdata = pathlib.Path(os.environ.get("APPDATA", ""))
    base = appdata / "Zotero" / "Zotero"
    ini = base / "profiles.ini"
    if ini.exists():
        parser = configparser.ConfigParser()
        parser.read(ini, encoding="utf-8")
        for section in parser.sections():
            if section.startswith("Profile") and parser.get(section, "Default", fallback="0") == "1":
                path = parser.get(section, "Path")
                is_relative = parser.get(section, "IsRelative", fallback="1") == "1"
                profile = base / path if is_relative else pathlib.Path(path)
                return profile / "prefs.js"
    profiles = base / "Profiles"
    if profiles.exists():
        for profile in profiles.iterdir():
            if (profile / "prefs.js").exists():
                return profile / "prefs.js"
    raise FileNotFoundError("Could not locate Zotero prefs.js; use --prefs")


def read_pref(text: str, name: str):
    pattern = re.compile(r'user_pref\("' + re.escape(name) + r'",\s*(.*?)\);')
    match = pattern.search(text)
    if not match:
        return None
    raw = match.group(1).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def request_json(url: str, token: str | None = None, payload: dict | None = None, timeout: int = 10):
    headers = {"Accept": "application/json, text/event-stream"}
    if token:
        headers["Authorization"] = "Bearer " + token
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.status, response.read().decode("utf-8", "replace")


def call_mcp_tool(port: int, token: str, name: str, arguments: dict) -> dict:
    _, body = request_json(
        f"http://127.0.0.1:{port}/llm-for-zotero/mcp",
        token,
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": name, "arguments": arguments}},
    )
    response = json.loads(body)
    if "error" in response:
        raise RuntimeError(response["error"])
    result = response.get("result", {})
    if result.get("isError"):
        raise RuntimeError(result.get("content", [{"text": "MCP tool returned an error"}])[0].get("text"))
    return json.loads(result.get("content", [{"text": "{}"}])[0].get("text", "{}"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the local Zotero MCP bridge")
    parser.add_argument("--prefs", type=pathlib.Path, help="Path to Zotero prefs.js")
    parser.add_argument("--port", type=int, help="Override port from Zotero prefs")
    parser.add_argument("--library-id", type=int, default=2, help="Zotero library ID (default: example group library; pass the team library ID)")
    args = parser.parse_args()

    try:
        prefs = args.prefs or find_default_prefs()
    except FileNotFoundError as exc:
        print(f"FAIL: {exc}")
        return 1

    text = prefs.read_text(encoding="utf-8")
    token = read_pref(text, TOKEN_PREF)
    groups = read_pref(text, GROUPS_PREF) or "core,literature"
    port = args.port or int(read_pref(text, PORT_PREF) or 23119)
    local_api = read_pref(text, "extensions.zotero.httpServer.localAPI.enabled")

    ok = True
    print(f"prefs: {prefs}")
    print(f"port: {port}")
    print(f"mcpToolGroups: {groups}")
    print(f"local API enabled: {local_api}")
    group_set = {group.strip() for group in groups.split(",")}
    write_enabled = "write" in group_set
    print(f"mode: {'WRITE' if write_enabled else 'READ-ONLY'}")
    if not token:
        print(f"FAIL: {TOKEN_PREF} is empty")
        return 1

    extensions = prefs.parent / "extensions.json"
    if extensions.exists():
        data = json.loads(extensions.read_text(encoding="utf-8"))
        by_id = {addon.get("id"): addon for addon in data.get("addons", [])}
        for plugin_id in EXPECTED_PLUGINS:
            addon = by_id.get(plugin_id)
            active = bool(addon and addon.get("active") and not addon.get("userDisabled") and not addon.get("appDisabled"))
            print(f"plugin: {plugin_id} active={active}")
            if not active:
                ok = False
    else:
        print(f"WARN: extensions.json not found at {extensions}")

    try:
        status, body = request_json(f"http://127.0.0.1:{port}/api/")
        print(f"GET /api/: HTTP {status}")
        if status != 200:
            ok = False
    except (urllib.error.URLError, OSError) as exc:
        print(f"FAIL: Zotero /api/ is not reachable on port {port}: {exc}")
        return 1

    try:
        status, body = request_json(
            f"http://127.0.0.1:{port}/llm-for-zotero/mcp",
            token,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "zotero-ai-research-check", "version": "1.0"},
                },
            },
        )
        print(f"MCP initialize: HTTP {status}")
        if '"result"' not in body:
            print("FAIL: MCP initialize did not return a result")
            ok = False

        status, body = request_json(
            f"http://127.0.0.1:{port}/llm-for-zotero/mcp",
            token,
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        )
        data = json.loads(body)
        tools = {tool.get("name") for tool in data.get("result", {}).get("tools", [])}
        print(f"MCP tools: {len(tools)}")
        required = set(REQUIRED_READ_TOOLS)
        if write_enabled:
            required |= REQUIRED_WRITE_TOOLS
        missing = sorted(required - tools)
        if missing:
            print("FAIL: missing tools: " + ", ".join(missing))
            ok = False
        else:
            print("required tools: OK")

        if write_enabled and "zotero_script" in tools:
            read_script = f"""
            const items = await Zotero.Items.getAll({args.library_id}, false);
            const bad = items.filter(i => i.isAttachment() && i.attachmentPath && /\\.pdf$/i.test(i.attachmentPath) && i.attachmentContentType !== "application/pdf");
            return {{ totalItems: items.length, missingPdfContentType: bad.map(i => i.id), count: bad.length }};
            """
            pdf_health = call_mcp_tool(port, token, "zotero_script", {
                "access": "library",
                "effect": "read",
                "libraryID": args.library_id,
                "description": "Check PDF attachments missing application/pdf content type",
                "script": read_script.strip(),
            })
            pdf_value = pdf_health.get("result", {}).get("returnValue", {})
            missing_pdf = pdf_value.get("count", None)
            if missing_pdf is None:
                print("WARN: PDF contentType check returned no count")
            else:
                print(f"PDF attachments missing contentType: {missing_pdf}")
                if missing_pdf:
                    print("FAIL: run scripts/repair_pdf_content_types.py to repair")
                    ok = False
        else:
            print("WARN: PDF contentType check skipped (zotero_script is not exposed)")
    except (urllib.error.URLError, OSError, json.JSONDecodeError, KeyError, RuntimeError) as exc:
        print(f"FAIL: MCP check failed: {exc}")
        return 1

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
