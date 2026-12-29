"""The same loop as loop.py, now as a LangGraph graph. What we get for it: every step is saved, so a conversation survives a restart.

        START -> think -> (tool calls?) -> act -> think -> ... -> END
"""
from __future__ import annotations

import operator
from dataclasses import dataclass
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime

from .tools import Desk, summary, tools

GAVE_UP = "I could not finish this in {n} steps. Please ask a colleague, and mention the order number."


class Talk(TypedDict):
    messages: Annotated[list[dict], operator.add]  # "add" means: new messages are appended to the old ones
    steps: int


@dataclass
class Context:
    """Things a step needs but that must never be saved with the conversation, such as the user's login token."""
    desk: Desk


def recent(messages: list[dict], turns: int = 6) -> list[dict]:
    """Only the last questions with everything that belongs to them. A long history costs money at every single step."""
    starts = [i for i, m in enumerate(messages) if m["role"] == "user"]
    return messages[starts[-turns]:] if len(starts) > turns else messages


def build(brain, checkpointer, max_steps: int, log):
    def think(state: Talk) -> dict:
        if state["steps"] >= max_steps:
            return {"messages": [{"role": "assistant", "text": GAVE_UP.format(n=max_steps), "calls": []}]}
        thought = brain.think(recent(state["messages"]), tools())
        log("model", what=brain.name, summary=f"{thought.tokens_in} tokens in, {thought.tokens_out} out")
        return {"messages": [thought.message()], "steps": state["steps"] + 1}

    def act(state: Talk, runtime: Runtime[Context]) -> dict:
        results = []
        for call in state["messages"][-1]["calls"]:
            output = runtime.context.desk.call(call["name"], call["args"])
            results.append({"id": call["id"], "name": call["name"], "output": output, "summary": summary(call["name"], output)})
        return {"messages": [{"role": "tool", "results": results}]}

    graph = StateGraph(Talk, context_schema=Context)
    graph.add_node("think", think)
    graph.add_node("act", act)
    graph.add_edge(START, "think")
    graph.add_conditional_edges("think", lambda state: "act" if state["messages"][-1]["calls"] else END, ["act", END])
    graph.add_edge("act", "think")
    return graph.compile(checkpointer=checkpointer)
