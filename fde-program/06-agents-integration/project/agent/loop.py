"""The whole idea of an agent in one small loop, without any framework. Read this first."""
from __future__ import annotations

from .tools import Desk, summary, tools


def run(question: str, brain, desk: Desk, max_steps: int = 8, show=print) -> str:
    messages = [{"role": "user", "text": question}]
    for step in range(1, max_steps + 1):
        thought = brain.think(messages, tools())             # 1. the model sees everything so far, and the list of tools
        messages.append(thought.message())
        if not thought.calls:                                # 2. words only: it is finished
            return thought.text
        results = []
        for call in thought.calls:                           # 3. OUR code runs the tools. The model only asked for it
            output = desk.call(call.name, call.args)
            show(f"  step {step}: {call.name}({', '.join(f'{k}={v}' for k, v in call.args.items())}) -> {summary(call.name, output)}")
            results.append({"id": call.id, "name": call.name, "output": output})
        messages.append({"role": "tool", "results": results})  # 4. the results go back in, and the loop starts again
    return "I could not finish this in time. Please ask a colleague."
