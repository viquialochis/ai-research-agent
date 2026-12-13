"""Multi-agent orchestration: planner -> parallel sub-agents -> synthesizer."""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from .agent import Agent, AgentResult
from .llm import LLM
from .tools import Toolbox

PLANNER = ("Split the user's research question into 2-4 independent sub-questions. "
           'Reply ONLY with a JSON list of strings, e.g. ["...", "..."].')
SYNTH = ("You are the lead researcher. Merge the sub-agent findings into one clear report "
         "in Markdown with a short summary, key points and the sources cited as [file.md].")


@dataclass
class Report:
    question: str
    subtasks: list[str]
    findings: list[AgentResult]
    report: str


class Orchestrator:
    def __init__(self, llm: LLM, toolbox: Toolbox, workers: int = 3):
        self.llm, self.toolbox, self.workers = llm, toolbox, workers

    def plan(self, question: str) -> list[str]:
        raw = self.llm.complete(f"PLAN: {question}", system=PLANNER)
        try:
            start, end = raw.index("["), raw.rindex("]") + 1
            subtasks = [str(s) for s in json.loads(raw[start:end]) if str(s).strip()]
        except ValueError:
            subtasks = []
        return subtasks[:4] or [question]

    def run(self, question: str) -> Report:
        subtasks = self.plan(question)
        with ThreadPoolExecutor(max_workers=self.workers) as pool:  # sub-agents run in parallel
            findings = list(pool.map(
                lambda t: Agent(self.llm, self.toolbox, name=f"sub:{t[:20]}").run(t), subtasks))
        notes = "\n\n".join(f"## {f.task}\n{f.answer}" for f in findings)
        report = self.llm.complete(f"SYNTHESIZE: {question}\n\nFINDINGS:\n{notes}", system=SYNTH)
        self.toolbox.write_note("last_report.md", report)
        return Report(question, subtasks, findings, report)
