# Changelog

Notable changes to the retail MCP sample are recorded here.

## Unreleased

### Added

- Contributor and agent guidance in `AGENTS.md`.
- Focused mocked tests for explicit outbound Azure credential construction and the embedding bearer-token HTTP contract.

### Changed

- Document the existing AzureOpenAI embedding API, Microsoft Entra authentication and deployment-name configuration accurately.
- Refresh application dependencies and hash-locked installation, pin container image digests, and isolate the Azure CLI from application packages.
- Refresh the pinned setup-python and create-pull-request actions used by the translation workflow.
- Clarify Co-op Translator attribution and its supported-language link, incorporating [@skytin1004's contribution](https://github.com/microsoft/MCP-Server-and-PostgreSQL-Sample-Retail/pull/36).
- Refresh optional chat-model deployment defaults and make model-version upgrades explicit while preserving the sample's embedding model.
- Clarify the thirteen-module learning path, setup and cleanup, four tool contracts, VS Code configuration and the distinction between runnable source and illustrative exercises.
- Clarify the separate `azd` prototype's limitations and link to current MCP, Foundry and Azure Developer CLI learning resources.

### Fixed

- Require an explicit outbound Azure identity selection with actionable configuration errors and no automatic credential fallback.
- Align embedding deployment-name configuration with the application.
- Check PostgreSQL over TCP before starting the application, rather than accepting the temporary initialization server's local socket.
- Correct walkthrough navigation, Compose service references and incomplete example prerequisites.

### Deferred

- The latest Foundry SDK and OpenAI v1 client migration require separate dependency-compatibility and application validation; the existing embedding client is retained.
