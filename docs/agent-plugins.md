# Agent Plugins adoption map

[Agent Plugins](https://agent-plugins.org) is an additive, portable distribution format for clients such as VS Code, Cursor, and GitHub Copilot. It does not replace ai-toolbox's Claude Code marketplace: Claude Code is not currently listed as a compatible Agent Plugins client, and its commands, hooks, and agents remain under the existing plugin layout.

## Status

The `agent-swarm` and `wts` pilot packages were removed in desplega 3.0.0. No package in this repository ships the Agent Plugins format now.

## ai-toolbox plugins

| Plugin | Recommendation | Why | Estimate |
| --- | --- | --- | --- |
| `desplega` (`base`) | Convert next | Its many immediate-child skills are the strongest portable asset. Keep commands, hooks, and agents as Claude-only capabilities and describe the reduced portable surface clearly. | 0.5-1 day |
| `file-review` | Convert | Three existing skills are portable; document that the local GUI/CLI is still a prerequisite. | 2-4 hours |

## Agent Swarm

Do both sides, in sequence: first publish an `agent-swarm` plugin containing its MCP connection plus a curated coordination/core-operations subset of the 52 template skills; then teach Agent Swarm to consume third-party Agent Plugins when it assembles skills for supported harnesses. Start with the publisher because it proves packaging, auth, versioning, and installation on real clients. Add consumer support as a second phase with strict manifest/schema validation, immediate-child skill discovery, and explicit handling of ignored vendor extension directories. Estimate 2-3 days for a curated publisher after auth is settled and 4-6 days for a safe client implementation with tests.

Picateclas is concurrently doing the MCP Registry `server.json` work in `desplega-ai/agent-swarm`; that is a different public-registry surface. `server.json` describes an MCP server to the MCP Registry; `plugin.json` packages skills and optional MCP configuration for Agent Plugins clients. They can share names, descriptions, repository URLs, and release automation, but neither manifest replaces the other.

## Desplega

Desplega should publish a focused plugin that pairs its MCP server with a small set of test-authoring, debugging, and result-interpretation skills. That creates a useful installable product surface inside compatible coding agents rather than a manifest-only marketing badge: users can author tests with Desplega's conventions and immediately execute or inspect them through MCP. Keep account/project authentication outside the package, document the portable subset separately from Claude-only automation, and pilot it after the Agent Swarm auth pattern is settled. Estimate 2-3 days for packaging and skills curation, plus 1-2 days if the MCP authentication flow needs client-facing work.
