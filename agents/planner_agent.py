from __future__ import annotations

import json
from typing import Any, Optional

from langchain_core.messages import HumanMessage


class PlannerAgent:
    """Creates a structured weekly roadmap for a user goal in JSON format."""

    def __init__(self, model: Any) -> None:
        self.model = model

    async def plan(self, user_goal: str, learning_path_prompt: Optional[str] = None) -> dict[str, Any]:
        prompt = f"""
You are a senior learning architect.
Create a practical weekly roadmap for the user's goal.
Return valid JSON only with this schema:
{{"goal": "string", "weeks": [{{"week": 1, "topics": ["topic 1", "topic 2"]}}]}}

Rules:
- Make the roadmap realistic and beginner-friendly.
- Use 4 to 8 weeks.
- Include 3 to 6 topics per week.
- Focus on the user's goal: {user_goal}

Additional context:
{learning_path_prompt or 'Create a structured learning path.'}
"""

        response = await self.model.ainvoke([HumanMessage(content=prompt)])
        content = getattr(response, "content", str(response))

        try:
            if isinstance(content, str):
                cleaned = content.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned.strip("`")
                    if cleaned.lower().startswith("json"):
                        cleaned = cleaned[4:].strip()
                return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        return {
            "goal": user_goal,
            "weeks": [
                {
                    "week": 1,
                    "topics": [topic.strip() for topic in content.splitlines() if topic.strip()],
                }
            ],
        }
