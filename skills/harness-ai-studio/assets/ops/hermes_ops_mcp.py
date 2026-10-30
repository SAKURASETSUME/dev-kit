#!/usr/bin/env python3
"""Hermes Ops MCP Server V2 — Claude Code 通过 MCP 协议调度 Hermes 做运维任务。

单工具设计：hermes_run 处理所有运维任务。Hermes 的记忆系统自动补全
项目路径、端口、密码、启动命令等——Ops-Agent 不需要传这些参数。
新增服务时更新 Hermes 记忆即可，无需改代码。

Claude Code 配置 (settings.json / .mcp.json):
{
  "mcpServers": {
    "hermes-ops": {
      "command": "/Users/ai/.hermes/hermes-agent/venv/bin/python3",
      "args": ["/Users/ai/.hermes/mcp-servers/hermes_ops_mcp.py"],
      "env": { "PATH": "/Users/ai/.local/bin:/usr/local/bin:/usr/bin:/bin" }
    }
  }
}
"""

import asyncio
import json
import subprocess
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

HERMES_BIN = "/Users/ai/.local/bin/hermes"
TIMEOUT = 180

server = Server("hermes-ops")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="hermes_run",
            description=(
                "调度 Hermes Agent 执行运维任务。Hermes 有完整项目记忆（路径/端口/"
                "密码/环境），自动补全参数。一个工具覆盖所有场景：编译、重启、查日志、"
                "修 MCP、环境检查、数据库迁移等。\n\n"
                "常用示例（Hermes 记忆自动解析服务名/项目名）：\n"
                '- 编译: "编译 alert 模块，返回 JSON {success, module, warnings, duration}"\n'
                '- 重启: "重启 alert 服务，返回 JSON {success, service, pid, port, health}"\n'
                '- 日志: "查 alert 最近 50 行日志，返回 JSON {service, errors, warnings, tail}"\n'
                '- 健康: "检查所有服务状态，返回 JSON {services: [{name, port, status, pid}]}"\n'
                '- MCP: "检查 Mnemosyne MCP 工具数，如果为 0 则修复并reload"'
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "运维任务描述（中文）。越具体越好，Hermes 会自动调用对应工具。",
                    },
                    "output_format": {
                        "type": "string",
                        "enum": ["text", "json"],
                        "default": "text",
                        "description": "text=自然语言回复；json=追加 JSON 输出指令，尽量返回可解析格式",
                    },
                    "toolsets": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "可选：限制工具集，如 ['terminal','file']。不传则全部可用。",
                    },
                },
                "required": ["prompt"],
            },
        ),
        Tool(
            name="hermes_health",
            description="验证 Hermes 是否在线且能正常执行任务。调度 hermes_run 前应先调此工具确认连通。",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "hermes_health":
        return await _health_check()
    if name == "hermes_run":
        return await _run_task(arguments)
    raise ValueError(f"Unknown tool: {name}")


def _build_prompt(args: dict) -> str:
    """Build the full prompt, optionally appending JSON format instruction."""
    prompt = args["prompt"]
    if args.get("output_format") == "json":
        suffix = "。仅输出合法 JSON，不要 Markdown 代码块包裹，不要解释文字"
        # Avoid double-adding
        if suffix not in prompt:
            prompt = prompt.rstrip("。") + suffix
    return prompt


async def _run_task(args: dict) -> list[TextContent]:
    prompt = _build_prompt(args)
    cmd = [HERMES_BIN, "-z", prompt, "--tui"]

    if args.get("toolsets"):
        cmd.extend(["-t", ",".join(args["toolsets"])])

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=TIMEOUT)
        output = stdout.decode("utf-8", errors="replace").strip()
        err = stderr.decode("utf-8", errors="replace").strip()

        # Try to parse as JSON for structured return
        if args.get("output_format") == "json":
            try:
                parsed = json.loads(output)
                return [TextContent(type="text", text=json.dumps(parsed, ensure_ascii=False))]
            except (json.JSONDecodeError, ValueError):
                pass  # fall through to raw text

        if proc.returncode != 0:
            text = f"[hermes exit={proc.returncode}]\n{output}"
            if err:
                text += f"\n--- stderr ---\n{err}"
        else:
            text = output or "(no output)"

        return [TextContent(type="text", text=text)]

    except asyncio.TimeoutError:
        return [TextContent(type="text", text=f'{{"error":"timeout after {TIMEOUT}s"}}')]
    except FileNotFoundError:
        return [TextContent(type="text", text=f'{{"error":"hermes binary not found at {HERMES_BIN}"}}')]


async def _health_check() -> list[TextContent]:
    try:
        proc = await asyncio.create_subprocess_exec(
            HERMES_BIN, "-z", "只回复 ok 两个字", "--tui",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=15)
        result = stdout.decode("utf-8", errors="replace").strip()
        if "ok" in result.lower():
            return [TextContent(type="text", text='{"status":"available"}')]
        return [TextContent(type="text", text=json.dumps({"status": "degraded", "raw": result[:200]}, ensure_ascii=False))]
    except asyncio.TimeoutError:
        return [TextContent(type="text", text='{"status":"timeout"}')]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"status": "unreachable", "error": str(e)}, ensure_ascii=False))]


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
