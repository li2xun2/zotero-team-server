#!/usr/bin/env python3
"""Repair PDF attachments whose contentType is missing.

Zotero requires attachment contentType == "application/pdf" for PDF annotation
validation. Some imported/synced PDFs can have an empty contentType; this script
finds those attachments through the Zotero object API and sets the metadata back
to application/pdf via a Zotero MCP zotero_script call.

It only changes contentType metadata. It does not delete files or annotations.
Run with Zotero open; use --dry-run to inspect the IDs first.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.error

from check_zotero_mcp import PORT_PREF, TOKEN_PREF, find_default_prefs, read_pref, request_json


def call_tool(port: int, token: str, name: str, arguments: dict):
    payload = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }
    _, body = request_json(f"http://127.0.0.1:{port}/llm-for-zotero/mcp", token, payload)
    return json.loads(body)


def tool_payload(response: dict) -> dict:
    if "error" in response:
        raise RuntimeError(response["error"])
    result = response.get("result", {})
    if result.get("isError"):
        raise RuntimeError(result.get("content", [{"text": "MCP tool returned an error"}])[0].get("text"))
    text = result.get("content", [{"text": "{}"}])[0].get("text", "{}")
    return json.loads(text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Repair missing PDF attachment content types")
    parser.add_argument("--prefs", type=pathlib.Path, help="Path to Zotero prefs.js")
    parser.add_argument("--port", type=int, help="Override Zotero MCP port")
    parser.add_argument("--library-id", type=int, default=2, help="Zotero library ID (default: example group library; pass the team library ID)")
    parser.add_argument("--dry-run", action="store_true", help="Only list attachments that would be repaired")
    args = parser.parse_args()

    try:
        prefs = args.prefs or find_default_prefs()
    except FileNotFoundError as exc:
        print(f"FAIL: {exc}")
        return 1

    text = prefs.read_text(encoding="utf-8")
    token = read_pref(text, TOKEN_PREF)
    port = args.port or int(read_pref(text, PORT_PREF) or 23119)
    if not token:
        print("FAIL: Zotero MCP token is not configured")
        return 1

    try:
        _, body = request_json(f"http://127.0.0.1:{port}/llm-for-zotero/mcp", token, {
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "pdf-contenttype-repair", "version": "1.0"},
            },
        })
        init = json.loads(body)
        if "error" in init:
            raise RuntimeError(init["error"])

        read_script = f"""
        const items = await Zotero.Items.getAll({args.library_id}, false);
        const bad = items.filter(i => i.isAttachment() && i.attachmentPath && /\\.pdf$/i.test(i.attachmentPath) && i.attachmentContentType !== "application/pdf");
        return {{ totalItems: items.length, missingPdfContentType: bad.map(i => i.id), count: bad.length }};
        """
        response = call_tool(port, token, "zotero_script", {
            "access": "library",
            "effect": "read",
            "libraryID": args.library_id,
            "description": "Check PDF attachments missing application/pdf content type",
            "script": read_script.strip(),
        })
        payload = tool_payload(response)
        if not payload.get("ok"):
            raise RuntimeError(payload.get("result", {}).get("error", "MCP read failed"))
        value = payload["result"]["returnValue"]
        missing = value.get("missingPdfContentType", [])
        print(f"checked PDF attachments; missing contentType: {len(missing)}")
        if missing:
            print("missing item IDs:", ", ".join(str(item_id) for item_id in missing))
        if not missing:
            return 0
        if args.dry_run:
            print("dry-run: no changes made")
            return 0

        write_script = f"""
        const ids = {json.dumps(missing)};
        const items = await Zotero.Items.getAsync(ids);
        const updated = [];
        for (const item of items) {{
          if (!item || !item.isAttachment()) continue;
          if (item.attachmentContentType === "application/pdf") continue;
          await env.snapshot(item);
          item.attachmentContentType = "application/pdf";
          await item.saveTx();
          updated.push(item.id);
        }}
        return {{ updatedCount: updated.length, updated }};
        """
        response = call_tool(port, token, "zotero_script", {
            "access": "library",
            "effect": "write",
            "libraryID": args.library_id,
            "description": "Set application/pdf content type on PDF attachments missing it",
            "script": write_script.strip(),
        })
        payload = tool_payload(response)
        if not payload.get("ok"):
            raise RuntimeError(payload.get("result", {}).get("error", "MCP write failed"))
        print("updated:", payload["result"]["returnValue"].get("updatedCount", 0))
        return 0
    except (urllib.error.URLError, OSError, RuntimeError, KeyError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
