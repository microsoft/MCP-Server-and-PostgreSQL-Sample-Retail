import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import DEFAULT, patch

from azure.core.credentials import AccessToken
from azure.core.exceptions import ClientAuthenticationError
import httpx

from mcp_server import sales_analysis_text_embeddings as embeddings


FACTORIES = {
    name: DEFAULT for name in (
        "AzureCliCredential", "ClientSecretCredential",
        "ManagedIdentityCredential", "WorkloadIdentityCredential",
    )
}
CLIENT_SETTINGS = {
    "AZURE_TENANT_ID": "00000000-0000-0000-0000-000000000001",
    "AZURE_CLIENT_ID": "00000000-0000-0000-0000-000000000002",
    "AZURE_CLIENT_SECRET": "synthetic-unit-test-secret",
}


class EmbeddingCredentialTests(unittest.TestCase):
    def test_only_selected_credential_is_constructed(self):
        with tempfile.TemporaryDirectory() as directory:
            token_file = Path(directory) / "projected-token"
            token_file.write_text("synthetic-test-token")
            cases = [
                ("client-secret", CLIENT_SETTINGS, "ClientSecretCredential", {
                    "tenant_id": CLIENT_SETTINGS["AZURE_TENANT_ID"],
                    "client_id": CLIENT_SETTINGS["AZURE_CLIENT_ID"],
                    "client_secret": CLIENT_SETTINGS["AZURE_CLIENT_SECRET"],
                }),
                ("managed-identity", {}, "ManagedIdentityCredential", {"client_id": None}),
                ("managed-identity", {"AZURE_CLIENT_ID": CLIENT_SETTINGS["AZURE_CLIENT_ID"]},
                 "ManagedIdentityCredential", {"client_id": CLIENT_SETTINGS["AZURE_CLIENT_ID"]}),
                ("workload-identity", {
                    **CLIENT_SETTINGS, "AZURE_FEDERATED_TOKEN_FILE": str(token_file),
                }, "WorkloadIdentityCredential", {
                    "tenant_id": CLIENT_SETTINGS["AZURE_TENANT_ID"],
                    "client_id": CLIENT_SETTINGS["AZURE_CLIENT_ID"],
                    "token_file_path": str(token_file),
                }),
                ("azure-cli", CLIENT_SETTINGS, "AzureCliCredential", {}),
            ]
            for mode, settings, selected, arguments in cases:
                with self.subTest(mode=mode, selected=selected), patch.dict(
                    os.environ, {"AZURE_OPENAI_AUTH_MODE": mode, **settings}, clear=True
                ), patch.multiple(embeddings, **FACTORIES) as factories:
                    self.assertIs(embeddings._create_azure_credential(), factories[selected].return_value)
                    for name, factory in factories.items():
                        if name == selected:
                            factory.assert_called_once_with(**arguments)
                        else:
                            factory.assert_not_called()

    def test_configured_endpoint_requires_explicit_mode(self):
        with patch.dict(os.environ, {"AZURE_OPENAI_ENDPOINT": "https://example.invalid"}, clear=True):
            with self.assertRaisesRegex(ValueError, "AZURE_OPENAI_AUTH_MODE"):
                embeddings.SemanticSearchTextEmbedding()

    def test_unconfigured_optional_embeddings_remain_disabled(self):
        with patch.dict(os.environ, {}, clear=True), patch.multiple(embeddings, **FACTORIES) as factories:
            self.assertFalse(embeddings.SemanticSearchTextEmbedding().is_available())
            for factory in factories.values():
                factory.assert_not_called()

    def test_invalid_or_incomplete_configuration_does_not_construct_credentials(self):
        cases = [
            ({}, "AZURE_OPENAI_AUTH_MODE"),
            ({"AZURE_OPENAI_AUTH_MODE": "unsupported"}, "AZURE_OPENAI_AUTH_MODE"),
            ({"AZURE_OPENAI_AUTH_MODE": "client-secret"}, "AZURE_TENANT_ID"),
            ({"AZURE_OPENAI_AUTH_MODE": "client-secret", **CLIENT_SETTINGS,
              "AZURE_CLIENT_SECRET": "YOUR_CLIENT_SECRET"}, "AZURE_CLIENT_SECRET"),
            ({"AZURE_OPENAI_AUTH_MODE": "managed-identity",
              "AZURE_CLIENT_ID": "YOUR_CLIENT_ID"}, "AZURE_CLIENT_ID"),
            ({"AZURE_OPENAI_AUTH_MODE": "workload-identity", **CLIENT_SETTINGS},
             "AZURE_FEDERATED_TOKEN_FILE"),
            ({"AZURE_OPENAI_AUTH_MODE": "workload-identity", **CLIENT_SETTINGS,
              "AZURE_FEDERATED_TOKEN_FILE": "/nonexistent/projected-token"},
             "AZURE_FEDERATED_TOKEN_FILE"),
        ]
        for settings, field in cases:
            with self.subTest(settings=list(settings), field=field), patch.dict(
                os.environ, settings, clear=True
            ), patch.multiple(embeddings, **FACTORIES) as factories:
                with self.assertRaisesRegex(ValueError, field):
                    embeddings._create_azure_credential()
                for factory in factories.values():
                    factory.assert_not_called()

    def test_static_authentication_cannot_override_selected_identity(self):
        for setting in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_AD_TOKEN"):
            with self.subTest(setting=setting), patch.dict(
                os.environ, {"AZURE_OPENAI_AUTH_MODE": "azure-cli", setting: "synthetic"},
                clear=True,
            ), patch.multiple(embeddings, **FACTORIES) as factories:
                with self.assertRaisesRegex(ValueError, setting):
                    embeddings._create_azure_credential()
                for factory in factories.values():
                    factory.assert_not_called()

    def test_constructor_failure_never_selects_another_identity(self):
        with patch.dict(os.environ, {
            "AZURE_OPENAI_AUTH_MODE": "client-secret", **CLIENT_SETTINGS,
        }, clear=True), patch.multiple(embeddings, **FACTORIES) as factories:
            factories["ClientSecretCredential"].side_effect = ClientAuthenticationError("synthetic failure")
            with self.assertRaises(ClientAuthenticationError):
                embeddings._create_azure_credential()
            for name, factory in factories.items():
                if name != "ClientSecretCredential":
                    factory.assert_not_called()

    def test_real_bearer_client_contract_and_token_refresh(self):
        real_client = embeddings.AzureOpenAI
        for lifetime, expected_tokens in ((3600, 1), (60, 2)):
            with self.subTest(lifetime=lifetime):
                scopes = []
                requests = []

                class Credential:
                    def get_token(self, *requested_scopes, **kwargs):
                        scopes.append(requested_scopes)
                        return AccessToken(f"synthetic-token-{len(scopes)}", int(time.time()) + lifetime)

                def respond(request):
                    requests.append(request)
                    self.assertEqual(request.url.path, "/openai/deployments/test-embedding/embeddings")
                    self.assertEqual(request.url.params["api-version"], "2024-02-01")
                    self.assertNotIn("api-key", request.headers)
                    body = json.loads(request.content)
                    self.assertEqual(body["input"], ["garden tools"])
                    self.assertNotIn("dimensions", body)
                    return httpx.Response(200, json={
                        "data": [{"embedding": [0.0] * 1536, "index": 0, "object": "embedding"}],
                        "model": "text-embedding-3-small", "object": "list",
                        "usage": {"prompt_tokens": 2, "total_tokens": 2},
                    })

                def create_client(**kwargs):
                    return real_client(
                        **kwargs, max_retries=0,
                        http_client=httpx.Client(transport=httpx.MockTransport(respond)),
                    )

                with patch.dict(os.environ, {
                    "AZURE_OPENAI_ENDPOINT": "https://example.invalid",
                    "EMBEDDING_MODEL_DEPLOYMENT_NAME": "test-embedding",
                }, clear=True), patch.object(
                    embeddings, "_create_azure_credential", return_value=Credential()
                ), patch.object(embeddings, "AzureOpenAI", side_effect=create_client):
                    tool = embeddings.SemanticSearchTextEmbedding()
                    try:
                        for _ in range(2):
                            self.assertEqual(len(tool.generate_query_embedding("garden tools")), 1536)
                    finally:
                        tool.openai_client.close()
                self.assertEqual(len(scopes), expected_tokens)
                self.assertTrue(all(s == ("https://cognitiveservices.azure.com/.default",) for s in scopes))
                self.assertEqual(requests[0].headers["authorization"], "Bearer synthetic-token-1")
                self.assertEqual(
                    requests[1].headers["authorization"], f"Bearer synthetic-token-{expected_tokens}"
                )

    def test_token_failure_reports_error_without_fallback(self):
        class Credential:
            def get_token(self, *scopes, **kwargs):
                raise ClientAuthenticationError("synthetic token failure")

        with patch.dict(os.environ, {
            "AZURE_OPENAI_ENDPOINT": "https://example.invalid",
            "AZURE_OPENAI_AUTH_MODE": "client-secret", **CLIENT_SETTINGS,
        }, clear=True), patch.multiple(embeddings, **FACTORIES) as factories:
            factories["ClientSecretCredential"].return_value = Credential()
            tool = embeddings.SemanticSearchTextEmbedding()
            try:
                with self.assertLogs(embeddings.logger, level="ERROR") as logs:
                    self.assertIsNone(tool.generate_query_embedding("garden tools"))
                self.assertIn("synthetic token failure", "\n".join(logs.output))
                self.assertNotIn(CLIENT_SETTINGS["AZURE_CLIENT_SECRET"], "\n".join(logs.output))
            finally:
                tool.openai_client.close()
            for name, factory in factories.items():
                if name != "ClientSecretCredential":
                    factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
