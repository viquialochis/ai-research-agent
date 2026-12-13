"""A ReAct-style agent: think -> pick a tool -> observe -> repeat -> answer.

The protocol is plain JSON so it works with ANY model (mock, Ollama, Claude):
    {"thought": "...", "tool": "search_knowledge", "args": {"query": "..."}}
    {"thought": "...", "final": "the answer"}
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from .llm import LLM
from .tools import Toolbox

SYSTEM = """You are a careful research agent. Use tools to gather evidence before answering.
Reply with ONE JSON object and nothing else:
  {{"thought": "...", "tool": "<tool name>", "args": {{...}}}}   to call a tool, or
  {{"thought": "...", "final": "<answer citing [file.md] sources>"}}   when done.
Available tools:
{tools}"""


@dataclass
class Step:
    thought: str
    tool: str | None = None
    args: dict | None = None
    observation: str | None = None
    final: str | None = None


@dataclass
class AgentResult:
    task: str
    answer: str
    steps: list[Step] = field(default_factory=list)


def parse_action(text: str) -> dict:
    """Extract the first JSON object from a model reply (models love adding prose)."""
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        return {"thought": "no json", "final": text.strip()}
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return {"thought": "invalid json", "final": text.strip()}


class Agent:
    def __init__(self, llm: LLM, toolbox: Toolbox, max_steps: int = 6, name: str = "agent"):
        self.llm, self.toolbox, self.max_steps, self.name = llm, toolbox, max_steps, name

    def run(self, task: str) -> AgentResult:
        system = SYSTEM.format(tools=self.toolbox.describe())
        history: list[Step] = []
        for _ in range(self.max_steps):
            prompt = self._render(task, history)
            action = parse_action(self.llm.complete(prompt, system=system))
            step = Step(thought=action.get("thought", ""))
            if "final" in action:
                step.final = str(action["final"])
                history.append(step)
                return AgentResult(task, step.final, history)
            step.tool, step.args = action.get("tool"), action.get("args") or {}
            step.observation = self.toolbox.call(step.tool or "", step.args)
            history.append(step)
        return AgentResult(task, "Stopped: step limit reached before a final answer.", history)

    @staticmethod
    def _render(task: str, history: list[Step]) -> str:
        lines = [f"TASK: {task}"]
        for i, s in enumerate(history, 1):
            lines.append(f"STEP {i} ACTION: {s.tool} {json.dumps(s.args)}")
            lines.append(f"STEP {i} OBSERVATION: {s.observation}")
        lines.append("Next JSON action:")
        return "\n".join(lines)
