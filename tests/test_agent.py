from pathlib import Path

from research_agent.agent import Agent, parse_action
from research_agent.llm import LLM
from research_agent.mock import research_mock
from research_agent.orchestrator import Orchestrator
from research_agent.tools import Toolbox

KB = Path(__file__).resolve().parent.parent / "knowledge"


def toolbox(tmp_path):
    return Toolbox(KB, tmp_path)


def test_parse_action_handles_prose_around_json():
    assert parse_action('Sure! {"thought": "x", "final": "done"} bye')["final"] == "done"
    assert parse_action("no json here")["final"] == "no json here"


def test_tools_search_and_calculator(tmp_path):
    tb = toolbox(tmp_path)
    assert "[agents.md]" in tb.call("search_knowledge", {"query": "agent loop tools"})
    assert tb.call("calculator", {"expression": "(12*4)/3"}) == "16.0"
    assert tb.call("calculator", {"expression": "__import__('os')"}).startswith("ERROR")
    assert tb.call("nope", {}).startswith("ERROR: unknown tool")


def test_read_document_is_sandboxed(tmp_path):
    assert "not allowed" in toolbox(tmp_path).call("read_document", {"name": "../README.md"})


def test_single_agent_uses_a_tool_then_answers(tmp_path):
    result = Agent(LLM(provider="mock", mock_fn=research_mock), toolbox(tmp_path)).run("multi-agent systems")
    assert result.steps[0].tool == "search_knowledge"
    assert result.steps[-1].final


def test_step_limit_stops_runaway_agent(tmp_path):
    loop = lambda s, p: '{"thought": "again", "tool": "calculator", "args": {"expression": "1+1"}}'
    result = Agent(LLM(provider="mock", mock_fn=loop), toolbox(tmp_path), max_steps=3).run("x")
    assert len(result.steps) == 3 and "limit" in result.answer


def test_orchestrator_runs_parallel_subagents_and_saves_report(tmp_path):
    report = Orchestrator(LLM(provider="mock", mock_fn=research_mock), toolbox(tmp_path)).run("RAG")
    assert len(report.subtasks) == 3 and len(report.findings) == 3
    assert report.report.startswith("# Research report")
    assert (tmp_path / "last_report.md").exists()
