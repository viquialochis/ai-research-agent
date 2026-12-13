"""Scripted policy that imitates a real model so the whole pipeline runs offline."""
from __future__ import annotations

import json
import re


def research_mock(system: str, prompt: str) -> str:
    if prompt.startswith("PLAN:"):
        topic = prompt[5:].strip().rstrip("?")
        return json.dumps([f"What is {topic}?", f"How is {topic} used in practice?",
                           f"What are the risks and limits of {topic}?"])
    if prompt.startswith("SYNTHESIZE:"):
        question = prompt.splitlines()[0][11:].strip()
        sections = re.findall(r"## (.+?)\n(.+?)(?=\n\n## |\Z)", prompt, re.S)
        body = "\n".join(f"- **{q.strip()}** {a.strip()[:300]}" for q, a in sections)
        return f"# Research report: {question}\n\n## Key findings\n{body}\n"
    # Agent loop: search first, then answer from the observation.
    task = re.search(r"TASK: (.+)", prompt).group(1)
    observations = re.findall(r"OBSERVATION: (.+?)(?=\nSTEP|\nNext JSON)", prompt, re.S)
    if not observations:
        return json.dumps({"thought": "I need evidence first.", "tool": "search_knowledge",
                           "args": {"query": task}})
    evidence = observations[-1].strip().split("\n\n")[0][:400]
    return json.dumps({"thought": "I have enough evidence.", "final": evidence})
