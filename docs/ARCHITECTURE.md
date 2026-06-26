# Architecture Notes

## Why StateGraph is used

LangGraph StateGraph provides a clear and extensible execution model for multi-step agent workflows. It allows the system to share information between nodes without relying on global state.

## Shared State

The workflow state carries:
- the user goal,
- planner output,
- research output,
- storage output,
- and the final structured response.

This makes the execution flow explicit and easy to extend.

## Async Execution

Each agent step is executed asynchronously, which makes the architecture more suitable for I/O-bound operations such as MCP tool calls and network-based resource discovery.

## Node Communication

The graph passes structured state from one node to the next. The supervisor orchestrates the flow while each specialist agent focuses on a single responsibility.

## Future Scalability

This design can grow naturally to include:
- evaluation and reflection agents,
- memory-backed conversation flows,
- parallelized research agents,
- and observability hooks for production monitoring.

## MCP and Tooling

The Model Context Protocol enables a clean abstraction layer between the application and external services. Instead of hard-coding every integration, the system can discover and use tools dynamically based on the current workflow.

### Why MCP is valuable

- Reduces direct coupling to vendor-specific APIs.
- Makes tool integration more portable.
- Supports enterprise-style tool governance.
- Improves maintainability and testing.
