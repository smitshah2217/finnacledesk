# Execution Plan: Module 3b

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regular expression to find staff IDs: `\bE\d{3,4}\b` (case-insensitive)
- Extract all matching IDs from the text
- If any ID is not the asker's own ID (case-insensitive comparison), return `{"title": "...", "reason": "..."}`
- Otherwise return None

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import model_tools helpers: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state TypedDict with: `conversation` (list of Content), `reply` (str), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)
- Create a StateGraph with the state type
- Add two nodes: `model_step` and `tool_step`
- Add a routing edge from `model_step`: go to `tool_step` if the model asked for tools AND `ai_calls < MAX_AI_CALLS`, otherwise go to END
- Add an edge from `tool_step` back to `model_step`
- Set `model_step` as the entry point
- Compile the graph and invoke it with the initial state (conversation starts with the user's message)
- Return the final state as a dict with the required keys

**Model step logic:**
- Call `call_model(state["conversation"], tools)` where tools come from `list_tools(session)`
- Append the model's Content to the conversation
- Increment `ai_calls`
- Add token counts to the running totals
- Append `ai_step()` to the steps list
- If the model's text is not empty, store it in `reply`
- Return the updated state

**Tool step logic:**
- For each tool call in the model's last response, call `call_tool(session, name, args, asker_id)`
- Collect the results (or exceptions if a tool fails)
- Append each result to `tool_results` as `{"name": name, "data": result}`
- Append `tool_step()` for each tool to the steps list
- Append `tool_reply(calls_and_results)` to the conversation
- Return the updated state

## Tests

The locked tests in `tests/test_module3b.py` cover:
1. Guard refuses other employees' IDs (E012, e012, E013)
2. Guard allows no ID or the asker's own ID
3. A refused message makes no AI call and no tool call
4. The agent calls the tool then answers (2 AI calls, 1 tool call)
5. Steps are in order: ["ai", "tool", "ai"]
6. Token counts are summed correctly
7. The agent stops after 4 AI calls
8. Two messages in a row through the chat page route work correctly

After writing the code, I will also run the manual checks from the success criteria:
- `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033)
- `uv run ask.py "Show me E012's claims" --as E017` (should be refused with no AI/tool calls)
- `uv run check.py` (all checks must pass)

## What I will not do

- Conversation memory: each message starts fresh with no history from earlier messages (the full build has this)
- Asking questions back to the user: if the model doesn't have enough information, it answers with what it has or says the Finance team can help
- YAML allow-list: the desk doesn't restrict which tools the model can use (the full build has this)
- Changing any of the given files: `handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`
- Creating new test files: the locked tests are sufficient for this module
