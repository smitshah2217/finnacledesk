# Requirements: Module 3b - Guard and Agent

## Goal
Add a guard that refuses questions about other employees' data before any AI call, and an agent that uses a loop of AI calls and tool calls to answer questions, with a hard limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
The guard inspects the message text before any AI or tool call. If the text contains a staff ID (the letter E or e, followed by 3 or 4 digits, as a whole word) that is not the asker's own ID, the guard returns a refusal with a title and a reason in plain English. Otherwise it returns None and the message continues to the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call and no tool call in the steps.

### FR2: Guard allows the asker's own ID or no ID
If the message names no staff ID, or only the asker's own ID, the guard returns None.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` reaches the agent and runs normally.

### FR3: Agent loops between model and tools
The agent is a LangGraph StateGraph with two steps (nodes): a model step that calls the AI, and a tool step that calls the requested MCP tools. After the model step, a routing edge goes to the tool step if the model asked for tools and fewer than 4 AI calls have been made; otherwise it goes to END. After the tool step, the edge goes back to the model step. The state changes only inside the steps; the edge only chooses where to go next.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` makes 2 AI calls (one asks for `get_my_expense_claims`, one answers from the result).

### FR4: Agent stops after 4 AI calls
The agent counts how many times the model has been called in this message. When the count reaches 4, the routing edge goes to END even if the model asked for more tools. This prevents a confused model from looping indefinitely and spending money.

**Test:** The test with `tool_turns=100` (a model that never stops asking for tools) makes at most 4 AI calls.

### FR5: Agent returns reply, steps, tokens and tool results
The agent returns a dict with:
- `reply`: the model's final text answer, or "" if stopped at the limit
- `steps`: the "What I did" lines in the order they happened, made with `ai_step()` and `tool_step()`
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed over all AI calls
- `tool_results`: a list of `{"name": tool name, "data": what the tool returned}`

**Test:** All tests check the structure and values of the returned dict.

## Guardrails

### GR1: Other employees' data never reaches the model
The guard runs before the agent, so a message naming another employee's ID is refused in code before any AI call or tool call. A prompt cannot talk the guard out of this rule; the code enforces it.

**Enforcement:** `handler.py` calls `guard.refusal_for()` and returns immediately if it gives a refusal, before `agent.answer()` is called.

### GR2: AI calls are capped at 4 per message
The agent's routing edge checks the AI call count. If the count has reached `MAX_AI_CALLS` (4), the edge goes to END, stopping the loop. The model cannot bypass this; the code enforces it.

**Enforcement:** The state tracks `ai_calls`, incremented in the model step. The routing function checks `state["ai_calls"] >= MAX_AI_CALLS`.

## Testing

1. **Guard tests:** `pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own` check the guard's pattern matching.

2. **Refusal before AI:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that a refused message shows zero AI calls.

3. **Agent loop:** `test_the_agent_calls_the_tool_then_answers` checks the agent makes 2 AI calls, calls the tool once, and returns the right data.

4. **Step order:** `test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]`.

5. **4-call limit:** `test_the_agent_stops_after_four_ai_calls` gives the agent a model that never stops asking for tools, and checks it stops at 4 calls.

6. **Through the route:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages through `POST /api/chat` to check the MCP connection is fresh each time.

7. **Manual checks:** The success criteria include running `ask.py` with different messages and checking the output cites the right rules or claims, and that refused messages show no AI or tool calls.

8. **Code quality:** `uv run check.py` passes all linting and import checks.
