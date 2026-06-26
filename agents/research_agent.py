from __future__ import annotations

from typing import Any, Optional


class ResearchAgent:
    """Uses MCP tools to discover YouTube resources for each roadmap topic."""

    def __init__(self, model: Any, mcp_client: Optional[Any] = None) -> None:
        self.model = model
        self.mcp_client = mcp_client

    async def research(self, planner_output: dict[str, Any]) -> list[dict[str, Any]]:
        topics = []
        for week in planner_output.get("weeks", []):
            for topic in week.get("topics", []):
                topics.append(topic)

        if not topics:
            return []

        tools = await self._get_tools()
        youtube_tool = self._find_youtube_tool(tools)

        resources: list[dict[str, Any]] = []
        for topic in topics:
            video_result = await self._search_youtube_topic(youtube_tool, topic)
            resources.append({
                "topic": topic,
                "video_title": video_result.get("title", "No video found"),
                "video_url": video_result.get("url", ""),
            })

        return resources

    async def _get_tools(self) -> list[Any]:
        if self.mcp_client is None:
            return []
        try:
            return await self.mcp_client.get_tools()
        except Exception:
            return []

    def _find_youtube_tool(self, tools: list[Any]) -> Optional[Any]:
        for tool in tools:
            name = getattr(tool, "name", "").lower()
            description = getattr(tool, "description", "").lower()
            if "youtube" in name or "youtube" in description or "video" in description:
                return tool
        return None

    async def _search_youtube_topic(self, tool: Optional[Any], topic: str) -> dict[str, Any]:
        if tool is None:
            return {"title": "No video tool available", "url": ""}

        search_query = f"{topic} beginner tutorial"
        payloads = [
            {"query": search_query},
            {"input": search_query},
            {"text": search_query},
            {"search_query": search_query},
            {"keyword": search_query},
            search_query,
        ]

        for payload in payloads:
            try:
                result = await self._invoke_tool(tool, payload)
                normalized = self._normalize_result(result)
                if normalized:
                    return normalized
            except Exception:
                continue

        return {"title": "No relevant video found", "url": ""}

    async def _invoke_tool(self, tool: Any, payload: Any) -> Any:
        if hasattr(tool, "ainvoke"):
            return await tool.ainvoke(payload)
        return tool.invoke(payload)

    def _normalize_result(self, result: Any) -> Optional[dict[str, Any]]:
        if isinstance(result, dict):
            title = result.get("title") or result.get("name") or result.get("video_title")
            url = result.get("url") or result.get("video_url") or result.get("link")
            if title and url:
                return {"title": str(title), "url": str(url)}
            for key in ("videos", "items", "results"):
                if isinstance(result.get(key), list) and result[key]:
                    return self._normalize_result(result[key][0])
        if isinstance(result, list) and result:
            return self._normalize_result(result[0])
        if isinstance(result, str) and result.strip():
            return {"title": result.strip()[:80], "url": ""}
        return None
