from __future__ import annotations

import json
from typing import Any, Optional


class StorageAgent:
    """Merges the roadmap and resources and attempts to save the result via MCP."""

    def __init__(self, model: Any, mcp_client: Optional[Any] = None) -> None:
        self.model = model
        self.mcp_client = mcp_client

    async def store(self, planner_output: dict[str, Any], research_output: list[dict[str, Any]]) -> dict[str, Any]:
        final_payload = {
            "goal": planner_output.get("goal", "Learning goal"),
            "weeks": planner_output.get("weeks", []),
            "resources": research_output,
        }

        tools = await self._get_tools()
        drive_tool = self._find_drive_tool(tools)
        if drive_tool is None:
            return {
                "success": False,
                "message": "No Google Drive MCP tool was available.",
                "tool_name": None,
                "saved_path": None,
            }

        payloads = [
            {
                "name": "learning_path.json",
                "content": json.dumps(final_payload, indent=2),
                "title": "learning_path.json",
            },
            {
                "filename": "learning_path.json",
                "content": json.dumps(final_payload, indent=2),
            },
            {
                "file_name": "learning_path.json",
                "text": json.dumps(final_payload, indent=2),
            },
            {
                "path": "learning_path.json",
                "content": json.dumps(final_payload, indent=2),
            },
        ]

        for payload in payloads:
            try:
                result = await self._invoke_tool(drive_tool, payload)
                return {
                    "success": True,
                    "message": "Learning path saved to Google Drive.",
                    "tool_name": getattr(drive_tool, "name", type(drive_tool).__name__),
                    "saved_path": "learning_path.json",
                    "result": result,
                }
            except Exception:
                continue

        return {
            "success": False,
            "message": "The Google Drive MCP tool was available but the save request failed.",
            "tool_name": getattr(drive_tool, "name", type(drive_tool).__name__),
            "saved_path": None,
        }

    async def _get_tools(self) -> list[Any]:
        if self.mcp_client is None:
            return []
        try:
            return await self.mcp_client.get_tools()
        except Exception:
            return []

    def _find_drive_tool(self, tools: list[Any]) -> Optional[Any]:
        for tool in tools:
            name = getattr(tool, "name", "").lower()
            description = getattr(tool, "description", "").lower()
            if "drive" in name or "google drive" in description or "drive" in description:
                return tool
        return None

    async def _invoke_tool(self, tool: Any, payload: Any) -> Any:
        if hasattr(tool, "ainvoke"):
            return await tool.ainvoke(payload)
        return tool.invoke(payload)
