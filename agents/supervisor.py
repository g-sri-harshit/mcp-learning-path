from __future__ import annotations

from typing import Any, Callable, Optional, TypedDict

from langchain_core.messages import AIMessage
from langgraph.graph import END, START, StateGraph

from .planner_agent import PlannerAgent
from .research_agent import ResearchAgent
from .storage_agent import StorageAgent


class WorkflowState(TypedDict, total=False):
    user_goal: str
    learning_path_prompt: str
    planner_output: dict[str, Any]
    research_output: list[dict[str, Any]]
    storage_output: dict[str, Any]
    final_response: dict[str, Any]


class SupervisorAgent:
    """Coordinates planner, research, and storage agents through an async LangGraph workflow."""

    def __init__(self, model: Any, mcp_client: Optional[Any] = None, tools: Optional[list[Any]] = None) -> None:
        self.model = model
        self.mcp_client = mcp_client
        self.tools = tools or []
        self.planner = PlannerAgent(model)
        self.research = ResearchAgent(model, mcp_client=mcp_client)
        self.storage = StorageAgent(model, mcp_client=mcp_client)
        self._graph = self._build_graph()

    async def run(
        self,
        user_goal: str,
        learning_path_prompt: Optional[str] = None,
        progress_callback: Optional[Callable[[str], None]] = None,
    ) -> dict[str, Any]:
        if progress_callback:
            progress_callback("Supervisor agent is coordinating the workflow... ✅")

        initial_state: WorkflowState = {
            "user_goal": user_goal,
            "learning_path_prompt": learning_path_prompt or "",
            "planner_output": {},
            "research_output": [],
            "storage_output": {},
            "final_response": {},
        }

        state = await self._graph.ainvoke(initial_state)

        planner_output = state.get("planner_output", {})
        research_output = state.get("research_output", [])
        storage_output = state.get("storage_output", {})

        if progress_callback:
            progress_callback("Planner agent created the learning path outline... ✅")
            progress_callback("Research agent gathered supporting resources... ✅")
            progress_callback("Storage agent completed the final handoff... ✅")

        messages = [
            AIMessage(content=f"Planner summary:\n{planner_output}"),
            AIMessage(content=f"Research summary:\n{research_output}"),
            AIMessage(content=f"Storage summary:\n{storage_output}"),
        ]

        return {
            "messages": messages,
            "planner_output": planner_output,
            "research_output": research_output,
            "storage_output": storage_output,
            "final_response": {
                "goal": planner_output.get("goal", user_goal),
                "weeks": planner_output.get("weeks", []),
                "resources": research_output,
                "storage": storage_output,
            },
        }

    def _build_graph(self) -> Any:
        workflow = StateGraph(WorkflowState)
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("research", self._research_node)
        workflow.add_node("storage", self._storage_node)

        workflow.add_edge(START, "planner")
        workflow.add_edge("planner", "research")
        workflow.add_edge("research", "storage")
        workflow.add_edge("storage", END)

        return workflow.compile()

    async def _planner_node(self, state: WorkflowState) -> WorkflowState:
        planner_output = await self.planner.plan(
            user_goal=state["user_goal"],
            learning_path_prompt=state.get("learning_path_prompt", ""),
        )
        return {"planner_output": planner_output}

    async def _research_node(self, state: WorkflowState) -> WorkflowState:
        research_output = await self.research.research(state.get("planner_output", {}))
        return {"research_output": research_output}

    async def _storage_node(self, state: WorkflowState) -> WorkflowState:
        storage_output = await self.storage.store(
            planner_output=state.get("planner_output", {}),
            research_output=state.get("research_output", []),
        )
        return {"storage_output": storage_output}
