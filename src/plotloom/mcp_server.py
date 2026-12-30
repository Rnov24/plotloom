"""Local MCP server over stdio (ENG-301, FR-055).

Minimal JSON-RPC 2.0 implementation of initialize / tools/list /
tools/call so Hermes, Claude Code, and Codex invoke identical tools:
query_bible, check_staleness, validate_schema, assemble_context,
stage_proposal. No canon-mutation tool exists by design.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import proposals
from .context import assemble
from .indexer import build_index, search, staleness
from .agents import ingest_result, make_packet
from .audit import ced_audit, chapter_state, pretag
from .lint import lint_workspace

TOOLS = [
    {"name": "query_bible", "description": "BM25 search over the workspace, "
     "hard-filtered to coordinates <= until (no future chapters).",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string"}, "until": {"type": "string"},
         "limit": {"type": "integer"}}, "required": ["query"]}},
    {"name": "check_staleness", "description": "Entities depending on an id (BFS).",
     "inputSchema": {"type": "object", "properties": {
         "entity_id": {"type": "string"}}, "required": ["entity_id"]}},
    {"name": "validate_schema", "description": "Run Layer 1 lint over the workspace.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "assemble_context", "description": "Bounded POV context pack.",
     "inputSchema": {"type": "object", "properties": {
         "pov": {"type": "string"}, "at": {"type": "string"},
         "query": {"type": "string"}}, "required": ["pov", "at"]}},
    {"name": "make_packet", "description": "Build a bounded subagent "
     "delegation packet (writer/critics/consolidator/editors).",
     "inputSchema": {"type": "object", "properties": {
         "role": {"type": "string"}, "scene": {"type": "string"},
         "spec": {"type": "string"},
         "problems": {"oneOf": [{"type": "array"}, {
             "type": "object", "properties": {
                 "issues": {"type": "array"}, "strengths": {"type": "array"},
                 "action": {"enum": ["PATCH", "ROLLBACK", "REWRITE"]},
                 "source_round": {"type": "integer", "minimum": 0}},
             "required": ["issues"]}]}},
         "required": ["role", "scene"]}},
    {"name": "pretag_scene", "description": "Regex pre-tag entities/"
     "dialogue in a scene (Layer 1 diagnostic, read-only).",
     "inputSchema": {"type": "object", "properties": {
         "scene": {"type": "string"}}, "required": ["scene"]}},
    {"name": "chapter_state", "description": "Editor-only chapter evidence and future plans.",
     "inputSchema": {"type": "object", "properties": {
         "coordinate": {"type": "string"}}, "required": ["coordinate"]}},
    {"name": "check_ced", "description": "Continuity Error Density "
     "audit over the terminal window (read-only).",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "ingest_result", "description": "Validate and stage a "
     "subagent result through the deterministic gates.",
     "inputSchema": {"type": "object", "properties": {
         "role": {"type": "string"}, "scene": {"type": "string"},
         "result": {"type": "object"}},
         "required": ["role", "scene", "result"]}},
    {"name": "stage_proposal", "description": "Stage a canon/draft promotion "
     "proposal for human approval. Never promotes directly.",
     "inputSchema": {"type": "object", "properties": {
         "proposal": {"type": "object"}}, "required": ["proposal"]}},
]


def call_tool(root: Path, name: str, args: dict) -> dict:
    """Dispatch one MCP tool call by name."""
    if name == "query_bible":
        return {"results": search(root, args["query"], args.get("until"),
                                  int(args.get("limit", 10)))}
    if name == "check_staleness":
        return {"dependents": staleness(root, args["entity_id"])}
    if name == "validate_schema":
        return lint_workspace(root)
    if name == "assemble_context":
        return assemble(root, args["pov"], args["at"], args.get("query", ""))
    if name == "make_packet":
        return make_packet(root, args["role"], args["scene"],
                           args.get("spec"), problems=args.get("problems"))
    if name == "pretag_scene":
        return pretag(root, args["scene"])
    if name == "chapter_state":
        return chapter_state(root, args["coordinate"])
    if name == "check_ced":
        return ced_audit(root)
    if name == "ingest_result":
        return ingest_result(root, args["role"], args["scene"], args["result"])
    if name == "stage_proposal":
        return proposals.stage(root, args["proposal"])
    raise ValueError(f"unknown tool: {name}")


def handle(root: Path, msg: dict) -> dict | None:
    """Handle one JSON-RPC message; None means no reply owed."""
    method, msg_id = msg.get("method"), msg.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05",
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "plotloom", "version": "0.1.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params", {})
        try:
            out = call_tool(root, params["name"], params.get("arguments", {}))
            result = {"content": [{"type": "text",
                                   "text": json.dumps(out, ensure_ascii=False)}],
                      "isError": False}
        except Exception as e:
            result = {"content": [{"type": "text", "text": str(e)}], "isError": True}
    elif method and method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": msg_id,
                "error": {"code": -32601, "message": f"unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def serve(root: Path, stdin=None, stdout=None) -> None:
    """Serve MCP over stdio until EOF."""
    root = Path(root)
    build_index(root)
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        response = handle(root, json.loads(line))
        if response is not None:
            stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            stdout.flush()
