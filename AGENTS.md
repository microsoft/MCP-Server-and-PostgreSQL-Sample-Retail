# Contributor and agent guidance

This repository teaches Model Context Protocol (MCP) with fictional retail data, PostgreSQL and semantic product search. Keep changes focused on the sample and explain concepts for developers learning database-backed MCP tools.

Read [README.md](README.md) for setup and [SECURITY.md](SECURITY.md) for private vulnerability reporting. This is an educational demonstration, not a production deployment template.

## Architecture and contracts

The application entry point is `python -m mcp_server.sales_analysis`. It uses `FastMCP` from the official MCP 1.x Python SDK and serves Streamable HTTP at `/mcp`; do not substitute the separate `fastmcp` package.

`mcp_server/sales_analysis.py` registers four tools: `get_multiple_table_schemas`, `execute_sales_query`, `get_current_utc_date` and `semantic_search_products`. Keep their names, parameters and response shapes consistent with the README and VS Code configuration. In particular, query results are compact JSON strings, not Python lists.

`sales_analysis_postgres.py` owns asyncpg database access, `sales_analysis_text_embeddings.py` owns embedding requests, and `config.py` reads configuration. `health_check.py` supplies a placeholder container check, not an MCP readiness probe. `docker-init/` and `data/` initialise the sample database. Follow the actual source and schema rather than illustrative lesson classes.

## Dependencies and local validation

Use Python 3.11 on Linux or WSL for the checked-in hash lock; Docker is the cross-platform setup route. Edit `requirements.in`, regenerate `requirements.lock.txt` with its documented command, retain SHA-256 hashes, and check compatibility before changing SDK major versions. Keep registry credentials and environment-specific package-source configuration out of tracked files.

In an activated development environment at the repository root, install and check the lock:

```bash
python -m pip install --require-hashes -r requirements.lock.txt
python -m pip check
git diff --check
```

Run `python -m unittest discover -s tests -p test_embedding_credentials.py` for the focused outbound Azure credential tests. They use synthetic configuration and mocked HTTP, not live Azure. The broader testing lesson remains illustrative, not an executable application suite. Report missing prerequisites and skipped checks accurately; package installation and syntax checks do not prove Azure inference, database isolation or full application integration.

For application changes, also exercise discovery and calls with the official MCP client against a fresh sample database. Review Compose container names, ports and volumes before starting: the default file uses fixed container names and published ports, so a different project name alone does not isolate a second stack. Never remove containers, volumes or Azure resources belonging to another environment.

## Foundry API, authentication and models

The embedding provider retains the `AzureOpenAI` client and API version `2024-02-01`. `AZURE_OPENAI_ENDPOINT` is an inference resource root, not a project-management endpoint or a full `/openai/v1/` URL. `EMBEDDING_MODEL_DEPLOYMENT_NAME` selects the deployment.

`AZURE_OPENAI_AUTH_MODE` explicitly selects `client-secret`, `managed-identity`, `workload-identity` or local-development `azure-cli`. Construct only that credential, without an unrestricted discovery chain or exception-driven fallback. Missing configuration must fail clearly when an endpoint is set; an intentionally unconfigured endpoint may disable the optional feature. Preserve the bearer scope `https://cognitiveservices.azure.com/.default` and reject inherited static credentials that conflict with the selected identity. This outbound identity does not authenticate incoming MCP callers.

The newer Foundry OpenAI v1 client requires a separate coherent SDK, endpoint, authentication and test update; do not describe credential selection as that migration. Check the [official API lifecycle guidance](https://learn.microsoft.com/en-us/azure/foundry/openai/api-version-lifecycle) and [embedding guidance](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/embeddings) before changing this path.

Preserve `text-embedding-3-small` version `1` and 1,536 dimensions unless a change includes an explicit stored-vector migration. Even a replacement with the same dimensions requires regenerating product embeddings. Verify exact model versions, deployment types, regional availability and lifecycle notices using official sources; retirement dates do not establish a separate deprecation date. Keep `NoAutoUpgrade` changes deliberate.

## Documentation and sample boundaries

Update the English README, related walkthrough sections, configuration examples and ordinary release notes together when their behaviour changes. The learning path has thirteen modules numbered `00` through `12`; their listed durations total 780 minutes before setup and troubleshooting.

Label incomplete or proposed snippets as illustrative. Do not describe proposed authentication, caching, testing or cloud components as shipped. The root `infra/` scripts provision AI resources; `azd/` is a separate incomplete prototype, not an interchangeable end-to-end deployment route.

Translations and translated images are generated by Co-op Translator. Edit the English source, not `translations/` or `translated_images/`. Check relative links, heading anchors and code fences after Markdown changes.

## Credentials and deployment safety

Keep `.env` files, tokens, real endpoints and credentials local; use `.env.template` only for placeholders. Never include secret values in logs, examples, commits or pull requests. The sample's store-profile header is demonstration metadata, not authenticated caller identity.

Cloud provisioning and live inference require explicit authorisation and an unambiguous subscription. Use dedicated disposable resources with a cleanup plan, account for identities created outside a resource group, and verify removal. Do not run deployment or destructive database exercises merely to check documentation.
