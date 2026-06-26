# Agent Documentation

## PlannerAgent

- Purpose: Convert a user goal into a clear weekly roadmap.
- Input: A user goal string and optional prompt context.
- Output: Structured JSON containing the goal and a list of weekly topics.
- Responsibilities:
  - Build a realistic learning roadmap.
  - Keep the output structured and machine-readable.
  - Prefer simple, beginner-friendly planning.
- Why it exists: It isolates planning from research and storage so each responsibility stays focused.

## ResearchAgent

- Purpose: Enrich the roadmap with external educational resources.
- Input: The planner output.
- Output: A list of topic-to-resource mappings, including video title and URL.
- Responsibilities:
  - Iterate through every topic in the roadmap.
  - Discover MCP tools dynamically.
  - Find relevant YouTube content.
  - Normalize the results into a consistent structure.
- How MCP tool discovery works: The agent uses the MCP client to request the available tools at runtime and selects the relevant tool by name or description.

## StorageAgent

- Purpose: Persist the final roadmap and research output.
- Input: The planner output and research output.
- Output: A success or failure payload indicating whether persistence succeeded.
- Responsibilities:
  - Merge the roadmap and resource data.
  - Prepare the final payload for storage.
  - Attempt to write the file to Google Drive using an MCP tool.
- How Google Drive MCP works: The agent looks for a Drive-capable MCP tool, builds a payload, and sends the save request through the MCP interface.

## SupervisorAgent

- Purpose: Coordinate the full workflow.
- Why orchestration is centralized: It ensures each stage runs in the right order and keeps shared state consistent.
- Shared workflow state: The supervisor holds planner output, research output, storage output, and the final response in a LangGraph state object.
- Execution order:
  1. Receive a user goal.
  2. Call PlannerAgent.
  3. Pass the planner output to ResearchAgent.
  4. Pass the planner and research output to StorageAgent.
  5. Collect the results into a single response.
- Error handling: Missing tools or failed persistence are captured as structured outputs instead of breaking the whole run.
