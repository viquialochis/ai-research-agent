# Model Context Protocol (MCP)

MCP is an open protocol that lets AI applications connect to tools and data through a standard interface. An MCP server exposes tools, resources and prompts; any MCP client (Claude, IDEs, other agents) can use them.

MCP is used in practice to connect agents to databases, ticketing systems, file stores and internal APIs without writing a custom integration for each model.

Risks of MCP include over-permissive servers and untrusted tool descriptions, so servers should follow least privilege and validate every input.
