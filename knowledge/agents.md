# AI agents

An AI agent is a language model that runs in a loop: it reasons about a goal, chooses a tool, observes the result and repeats until the task is done. This pattern is often called ReAct (reason + act).

Agents are used in practice for coding assistants, customer support, research, data analysis and workflow automation, where the steps cannot be fully specified in advance.

The main risks of agents are runaway loops, wrong tool calls, prompt injection from tool outputs and cost. Good agents use step limits, sandboxed tools, human approval for risky actions and logging of every step.
