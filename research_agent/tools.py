"""Tools the agent can call. Each tool is a plain function plus a JSON-style spec.

Safety: file tools are sandboxed to a workspace folder, the calculator never uses
eval() on arbitrary code, and every tool returns a string (errors included) so the
agent can recover instead of crashing.
"""
from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Tool:
    name: str
    description: str
    params: dict[str, str]
    fn: Callable[..., str]


@dataclass
class Toolbox:
    knowledge_dir: Path
    workspace: Path
    tools: dict[str, Tool] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.workspace.mkdir(parents=True, exist_ok=True)
        for t in (
            Tool("search_knowledge", "Keyword search over the local knowledge base. Returns the best passages.",
                 {"query": "what to look for"}, self.search_knowledge),
            Tool("read_document", "Read a full document from the knowledge base by file name.",
                 {"name": "file name, e.g. agents.md"}, self.read_document),
            Tool("calculator", "Evaluate a basic arithmetic expression safely.",
                 {"expression": "e.g. (12 * 4) / 3"}, self.calculator),
            Tool("write_note", "Save a note to the workspace (persistent memory between runs).",
                 {"name": "file name", "content": "text"}, self.write_note),
        ):
            self.tools[t.name] = t

    def describe(self) -> str:
        return "\n".join(f"- {t.name}({', '.join(t.params)}): {t.description}" for t in self.tools.values())

    def call(self, name: str, args: dict) -> str:
        tool = self.tools.get(name)
        if tool is None:
            return f"ERROR: unknown tool '{name}'. Available: {', '.join(self.tools)}"
        try:
            return tool.fn(**{k: v for k, v in args.items() if k in tool.params})
        except Exception as exc:  # tools must never crash the agent loop
            return f"ERROR in {name}: {exc}"

    # -- implementations -----------------------------------------------------
    def search_knowledge(self, query: str, k: int = 3) -> str:
        terms = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2}
        scored = []
        for path in sorted(self.knowledge_dir.glob("*.md")):
            for para in path.read_text(encoding="utf-8").split("\n\n"):
                words = re.findall(r"[a-z0-9]+", para.lower())
                score = sum(words.count(t) for t in terms)
                if score:
                    scored.append((score, path.name, para.strip()))
        scored.sort(key=lambda x: -x[0])
        if not scored:
            return "No results."
        return "\n\n".join(f"[{name}] {para}" for _, name, para in scored[:k])

    def read_document(self, name: str) -> str:
        path = (self.knowledge_dir / name).resolve()
        if self.knowledge_dir.resolve() not in path.parents:
            return "ERROR: access outside the knowledge base is not allowed."
        return path.read_text(encoding="utf-8")[:4000]

    def write_note(self, name: str, content: str) -> str:
        path = (self.workspace / Path(name).name).resolve()
        path.write_text(content, encoding="utf-8")
        return f"Saved {path.name} ({len(content)} chars)."

    def calculator(self, expression: str) -> str:
        ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
               ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg,
               ast.Mod: operator.mod}

        def ev(node):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in ops:
                return ops[type(node.op)](ev(node.left), ev(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
                return ops[type(node.op)](ev(node.operand))
            raise ValueError("only numbers and + - * / % ** are allowed")

        return str(ev(ast.parse(expression, mode="eval").body))
