"""Command line entry point:  python -m research_agent "your question" """
from __future__ import annotations

import argparse
from pathlib import Path

from .agent import Agent
from .llm import LLM
from .mock import research_mock
from .orchestrator import Orchestrator
from .tools import Toolbox

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Multi-agent research assistant")
    ap.add_argument("question")
    ap.add_argument("--single", action="store_true", help="use one agent instead of the multi-agent team")
    ap.add_argument("--knowledge", default=str(ROOT / "knowledge"))
    ap.add_argument("--workspace", default="output")
    ap.add_argument("--trace", action="store_true", help="print every thought / tool call")
    args = ap.parse_args(argv)

    llm = LLM(mock_fn=research_mock)
    toolbox = Toolbox(Path(args.knowledge), Path(args.workspace))
    print(f"LLM: {llm.provider} ({llm.model})\n")

    if args.single:
        result = Agent(llm, toolbox).run(args.question)
        if args.trace:
            for i, s in enumerate(result.steps, 1):
                print(f"[{i}] {s.thought} -> {s.tool or 'final'} {s.args or ''}")
        print(result.answer)
        return

    report = Orchestrator(llm, toolbox).run(args.question)
    if args.trace:
        for f in report.findings:
            print(f"--- sub-agent: {f.task}")
            for i, s in enumerate(f.steps, 1):
                print(f"  [{i}] {s.thought} -> {s.tool or 'final'} {s.args or ''}")
        print()
    print(report.report)
    print(f"\nSaved to {Path(args.workspace) / 'last_report.md'}")
