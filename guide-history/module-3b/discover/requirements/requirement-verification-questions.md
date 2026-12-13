# Requirement Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When the guard checks for other employees' IDs, should it:

A. Match only the exact pattern E followed by exactly 3 digits (E012, e012)?  
B. Match E followed by 2 or more digits (E12, E012, E0123)?  
C. Match any word starting with E and containing digits?  
D. Other (please describe)

**Recommended: A** — The tests show E012 and e012, and FinWorks staff IDs in the data follow this pattern (3 digits).

[Answer]:The letter E, in capitals or not, followed by three or four digits, as a whole word.

---

## Question 2: Multiple staff IDs in one message
If a message mentions two other employees' IDs (for example "Compare E012's claims to E013's"), should the guard:

A. Refuse the message (any other employee's ID triggers the refusal)?  
B. Allow it if at least one ID is the asker's own?  
C. Other (please describe)

**Recommended: A** — The simplest rule: any mention of another employee's ID is refused, which the guardrail's purpose (never reach the model with another's data) makes clear.

[Answer]:Refuse the message

---

## Question 3: LangGraph state structure
The agent's state should track:

A. Only the conversation (list of Content), and compute the rest in the final return?  
B. Conversation, reply text, steps list, token counts, tool results, and AI call count?  
C. Other (please describe)

**Recommended: B** — Each step appends to the lists as it runs, so the final state has everything the return needs, and the AI call count is checked in the routing edge.

[Answer]:Conversation, reply text, steps list, token counts, tool results, and AI call count

---

## Question 4: When the agent stops at the 4-call limit
If the model reaches 4 AI calls without giving a text answer (still asking for tools), the agent should:

A. Return with an empty reply ("") and the steps that happened?  
B. Return a fallback message like "I couldn't answer that"?  
C. Other (please describe)

**Recommended: A** — The test expects an empty reply when stopped at the limit, and `handler.py` replaces empty replies with FINANCE_TEAM_REPLY anyway.

[Answer]:Return with an empty reply ("") and the steps that happened

---

## Question 5: Tool call errors
If a tool call fails (for example the MCP server raises an error), the agent should:

A. Stop immediately and return the error?  
B. Give the error to the model in the tool_reply, and let the model respond?  
C. Other (please describe)

**Recommended: B** — The model can explain what went wrong in plain words. `model_tools.tool_step()` already handles errors by showing "failed" in the step detail.

[Answer]:Give the error to the model in the tool_reply, and let the model respond

---

## Question 6: LangGraph END node
The routing edge after the model step should go to:

A. The tool step if there are tool_calls, otherwise END?  
B. The tool step if there are tool_calls AND fewer than MAX_AI_CALLS, otherwise END?  
C. Other (please describe)

**Recommended: B** — The 4-call limit is enforced in the edge: if the model wants tools but has used 4 calls already, the edge goes to END instead of looping.

[Answer]: The tool step if there are tool_calls AND fewer than MAX_AI_CALLS, otherwise END

---

## Assumptions

1. **Staff ID case-insensitivity**: The guard matches both E012 and e012, as the tests show.
2. **LangGraph version 1.2.16**: The pinned version is used; I will not change it.
3. **No conversation memory**: Each message starts fresh; history is not kept between messages (this module only).
4. **The asker's own ID is allowed**: "Show me E017's claims" from E017 is not refused.
5. **Tools are listed once**: `list_tools(session)` is called once at the start, not on every AI call.
