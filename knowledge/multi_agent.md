# Multi-agent systems

A multi-agent system splits work between several agents. A common design is an orchestrator (planner) that breaks a goal into sub-tasks, sub-agents that solve them in parallel with their own context, and a synthesizer that merges the results.

Multi-agent setups are used in practice for deep research, large code migrations and document processing, because each sub-agent keeps a small, focused context.

Risks of multi-agent systems include higher token cost, duplicated work and inconsistent answers between agents, so the synthesizer must reconcile conflicts and cite sources.
