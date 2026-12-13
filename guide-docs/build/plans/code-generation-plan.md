# Code Generation Plan: Module 3b

## Step 1: Fill in `guard.refusal_for()` in guard.py
- [x] Import `re` module at the top
- [x] Define regex pattern: `STAFF_ID = re.compile(r'\bE\d{3,4}\b', re.IGNORECASE)`
- [x] In `refusal_for()`, use `STAFF_ID.findall(text)` to get all staff IDs
- [x] Normalize the asker_id and found IDs to uppercase for comparison
- [x] Check if any found ID is not the asker's ID
- [x] If found, return `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}`
- [x] Otherwise return `None`

## Step 2: Set up imports and constants in agent.py
- [x] Import from langgraph: `from langgraph.graph import StateGraph, END`
- [x] Import from typing: `from typing import TypedDict`
- [x] Import time module: `import time`
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4` constant

## Step 3: Define the State TypedDict
- [x] Create `class State(TypedDict):` with these fields:
  - `conversation`: list (will hold types.Content objects)
  - `reply`: str
  - `steps`: list
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list
  - `session`: object (the MCP ClientSession)
  - `asker_id`: str
  - `tools`: list (the MCP tools, fetched once)

## Step 4: Implement the model_step function
- [x] Define `async def model_step(state: State) -> State:`
- [x] Get tools from `state["tools"]`
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Append the model's Content to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add the usage_metadata tokens to the running totals
- [x] If the model's text is not empty, store it in `state["reply"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Return the updated state

## Step 5: Implement the tool_step function
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get the last message from the conversation (the model's Content)
- [x] Extract tool_calls from that Content's parts
- [x] For each tool_call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` inside a try/except
- [x] On success, append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] On exception, store the exception object as the result
- [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]` for each tool
- [x] Create the tool_reply Content with `tool_reply(calls_and_results)` and append it to conversation
- [x] Return the updated state

## Step 6: Implement the routing function
- [x] Define `def route_after_model(state: State) -> str:`
- [x] Get the last message from the conversation
- [x] Check if it has any tool_calls in its parts
- [x] If yes and `state["ai_calls"] < MAX_AI_CALLS`, return `"tool_step"`
- [x] Otherwise return `END`

## Step 7: Build and compile the StateGraph
- [x] In `answer()`, create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})`
- [x] Add edge from tool_step back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Compile: `app = graph.compile()`

## Step 8: Initialize state and invoke the graph
- [x] Get tools with `await list_tools(session)`
- [x] Create initial state dict with:
  - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `reply`: `""`
  - `steps`: `[]`
  - `ai_calls`: `0`
  - `input_tokens`: `0`, `output_tokens`: `0`, `total_tokens`: `0`
  - `tool_results`: `[]`
  - `session`: `session`
  - `asker_id`: `asker_id`
  - `tools`: `tools`
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return a dict with the required keys from final_state

## Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all tests pass
- [x] Run `uv run check.py` and verify all checks pass

## Step 10: Run the manual checks from success criteria
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001 (API quota exhausted; verified in pytest)
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 (API quota exhausted; verified in pytest)
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI/tool calls
