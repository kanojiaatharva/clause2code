"""Persistent stdio JSON-RPC client for @iqidis/blackboard-mcp."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any


def _load_server_command(project_dir: Path) -> tuple[str, list[str]]:
    cfg_path = project_dir / ".agents" / "mcp_config.json"
    command_name = "npx"
    args = ["-y", "@iqidis/blackboard-mcp"]
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        bb = cfg.get("mcpServers", {}).get("blackboard")
        if bb and bb.get("command"):
            command_name = str(bb["command"])
            args = [str(a) for a in bb.get("args", args)]
    resolved = shutil.which(command_name)
    if not resolved:
        raise RuntimeError(f"Could not find MCP server command '{command_name}' on PATH.")
    return resolved, args


class BlackboardMCPClient:
    """Thin persistent stdio MCP client for @iqidis/blackboard-mcp (zero LLM cost)."""

    def __init__(self, project_dir: Path, timeout: float = 60.0) -> None:
        self.project_dir = project_dir.resolve()
        self.timeout = timeout
        self._proc: subprocess.Popen[str] | None = None
        self._next_id = 1
        self.server_info: dict[str, Any] = {}

    def __enter__(self) -> BlackboardMCPClient:
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    def start(self) -> None:
        if self._proc is not None:
            return
        cmd, args = _load_server_command(self.project_dir)
        env = dict(os.environ)
        env["CLAUDE_PROJECT_DIR"] = str(self.project_dir)
        self._proc = subprocess.Popen(
            [cmd, *args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            env=env,
        )
        init_res = self._request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "clause2code", "version": "0.1.0"},
            },
        )
        self.server_info = init_res.get("serverInfo", {})
        self._notify("notifications/initialized")

    def close(self) -> None:
        if self._proc is None:
            return
        proc = self._proc
        self._proc = None
        try:
            if proc.stdin:
                proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()

    def _send(self, payload: dict[str, Any]) -> None:
        assert self._proc is not None and self._proc.stdin is not None
        self._proc.stdin.write(json.dumps(payload) + "\n")
        self._proc.stdin.flush()

    def _notify(self, method: str, params: dict[str, Any] | None = None) -> None:
        msg: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)

    def _request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        assert self._proc is not None and self._proc.stdout is not None
        req_id = self._next_id
        self._next_id += 1
        self._send({"jsonrpc": "2.0", "id": req_id, "method": method, "params": params})
        while True:
            line = self._proc.stdout.readline()
            if not line:
                stderr_out = ""
                if self._proc.stderr:
                    stderr_out = self._proc.stderr.read()
                raise RuntimeError(
                    f"Blackboard MCP server terminated unexpectedly during '{method}'. stderr={stderr_out[:400]}"
                )
            stripped = line.strip()
            if not stripped.startswith("{"):
                continue
            msg = json.loads(stripped)
            if msg.get("id") != req_id:
                continue
            if "error" in msg:
                raise RuntimeError(f"Blackboard MCP error in '{method}': {msg['error']}")
            return msg.get("result", {})

    def list_tools(self) -> list[str]:
        res = self._request("tools/list", {})
        return [t["name"] for t in res.get("tools", [])]

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        res = self._request("tools/call", {"name": name, "arguments": arguments})
        if res.get("isError"):
            raise RuntimeError(f"Blackboard tool '{name}' failed: {res}")
        content = res.get("content", [])
        if content and content[0].get("type") == "text":
            text = content[0]["text"]
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return text
        return res
