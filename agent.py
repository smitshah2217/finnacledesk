"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, updated by the model and tool steps."""
    conversation: list  # list of types.Content
    reply: str
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    session: ClientSession
    asker_id: str
    tools: list


async def model_step(state: State) -> State:
    """Call the AI model with the current conversation and tools.
    
    The model either answers with text or asks for tools. This step updates:
    - conversation: appends the model's Content
    - ai_calls: incremented by 1
    - token counts: added to running totals
    - reply: set to the model's text if not empty
    - steps: appends an ai_step
    """
    result = await call_model(state["conversation"], state["tools"])
    
    state["conversation"].append(result["content"])
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    if result["text"]:
        state["reply"] = result["text"]
    
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    return state


async def tool_step(state: State) -> State:
    """Call the tools the model requested.
    
    For each tool call in the model's last message:
    - Call the tool through the MCP session
    - Collect the result (or exception if the tool fails)
    - Append to tool_results
    - Append a tool_step to steps
    
    Then append a tool_reply message to the conversation for the model to read.
    """
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for tool_call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
            state["tool_results"].append({"name": tool_call.name, "data": result})
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(make_tool_step(tool_call.name, result, seconds))
        calls_and_results.append((tool_call, result))
    
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model step.
    
    If the model asked for tools AND we haven't hit the AI call limit,
    go to the tool step. Otherwise, end the conversation.
    """
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, "function_call"))
    
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    else:
        return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.add_conditional_edges("model_step", route_after_model, {"tool_step": "tool_step", END: END})
    graph.add_edge("tool_step", "model_step")
    graph.set_entry_point("model_step")
    app = graph.compile()
    
    # Get the available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

