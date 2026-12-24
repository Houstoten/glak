# Model Context Protocol

Standardize communication between AI applications and external tools via a universal JSON-RPC 2.0 protocol layer that eliminates bespoke integration wiring.

Also called: MCP, MCP Protocol, AI Tool Integration Protocol

## Seen in these pages
- [Give an AI agent your knowledge or tools](../give-an-ai-agent-knowledge-and-tools.md): Lets different clients call the same tools. Leave it out if files or an existing command are enough.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): In the Cline example, tools from outside servers arrive through this protocol, and the VS Code extension approves them automatically by default.

## In a real project: github/github-mcp-server
GitHub's official MCP server, which gives AI applications access to GitHub.

- What it does: One server offers GitHub actions as MCP tools, so each AI application does not need its own GitHub integration. Tools are grouped, and only some groups are on by default.
- Limits: The protocol standardises the connection, not the judgement. The host still has to decide which calls to allow, and every tool description uses space in the model's context.
- The server tells clients that it has tools, prompts and resources. https://github.com/github/github-mcp-server/blob/66db608f41cb/pkg/github/server.go#L106-L121
- Groups marked as default. The next one, for Git, has no such mark. https://github.com/github/github-mcp-server/blob/66db608f41cb/pkg/github/tools.go#L33-L50
- 2025-10-06 (pull request, merged): "102 tools consuming 64.6k tokens by default" All tools were on at first. The authors say that models struggle with too many choices. The new default had 52 tools and 30.3k tokens by their own count. https://github.com/github/github-mcp-server/pull/1159

## Problem
LLM-powered applications require access to external tools, databases, APIs, and services to operate effectively in production environments.

## How it works
Define a client-server architecture with a standardized JSON-RPC 2.0 protocol layer organized into three participant roles and two communication layers. The Host is the AI application (IDE, chat interface, coding assistant) that coordinates one or more MCP Clients. Each Client maintains a dedicated one-to-one connection to a single MCP Server, handling capability negotiation and message routing. The Server is a program that exposes tools, resources, and prompts through the protocol.

## Fits when
- AI applications integrating with multiple external tools and data sources where the M-times-N connector explosion is a real maintenance burden
- Multi-model environments where the same tools must work across Claude, ChatGPT, Gemini, and other LLM providers without rewiring
- Agent architectures requiring dynamic tool discovery and invocation at runtime rather than statically compiled tool sets
- Internal enterprise automations connecting AI to controlled data sources such as HR systems, finance databases, project management, and CI/CD pipelines

## Leave it out when
- Performance-critical paths where 0.5-1 second per tool call is unacceptable, such as trading systems or real-time control loops
- Single-model single-integration projects where a direct API call or function calling suffices without protocol overhead
- Systems handling sensitive user-supplied free text where prompt injection through tool descriptions poses unacceptable risk
- Applications requiring fully deterministic behavior with guaranteed and reproducible execution paths

## Costs
- Adds 0.5-1 second latency per MCP call due to JSON-RPC round-trips and process-boundary crossings, compounding across multi-step tool chains into multi-second overhead
- Introduces non-deterministic behavior because LLM-driven tool selection means the model may call wrong tools, miss relevant ones, or chain them in unexpected sequences
- Expands the security attack surface through prompt injection via tool descriptions, confused deputy attacks on proxy servers, over-permissioned servers, and symlink bypass vulnerabilities
- Suffers from immature authentication ecosystem where many deployed servers lack proper auth despite the specification including OAuth 2.1 support

## Instead of it
- [Tool Use (Function Calling)](tool-use.md): Take plain tool calls when one application uses a few of its own functions. A separate protocol adds nothing there.
- [Agent-to-Agent Protocol](agent-to-agent-protocol.md): Standardize how autonomous AI agents discover capabilities, delegate tasks, and exchange multimodal messages across vendor and framework boundaries via an open JSON-RPC 2.0 protocol.

## Often used together in the pages
[Tool Use (Function Calling)](tool-use.md), [Least Privilege](least-privilege.md), [Agent Evaluation](agent-evaluation.md), [Context Engineering](context-engineering.md), [Plugin Architecture](plugin-architecture.md), [Semantic Versioning](semantic-versioning.md)
