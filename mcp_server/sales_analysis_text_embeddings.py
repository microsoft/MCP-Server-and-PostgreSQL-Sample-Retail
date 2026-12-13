#!/usr/bin/env python3
"""
Customer Sales Semantic Search Tool

This module provides semantic search functionality for products using Azure OpenAI embeddings.
It generates embeddings for user queries and finds similar products using pgvector cosine similarity.

Usage:
    from mcp_server.sales_analysis_text_embeddings import SemanticSearchTextEmbedding

    tool = SemanticSearchTextEmbedding()
    embedding = tool.generate_query_embedding("waterproof electrical box")

Requirements:
    - Azure OpenAI configured
    - openai package
    - azure-identity package
"""

import logging
import os
from pathlib import Path
from typing import List, Optional

from azure.core.credentials import TokenCredential
from azure.identity import (
    AzureCliCredential,
    ClientSecretCredential,
    ManagedIdentityCredential,
    WorkloadIdentityCredential,
    get_bearer_token_provider,
)
from openai import AzureOpenAI

# Configure basic logging to show INFO level messages
logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger(__name__)


def _required_setting(name: str) -> str:
    value = os.getenv(name, "")
    cleaned = value.strip()
    if not cleaned or cleaned.upper().startswith(("YOUR_", "<")) or cleaned == "change-me":
        raise ValueError(f"{name} must be configured for the selected Azure authentication mode")
    return value if name == "AZURE_CLIENT_SECRET" else cleaned


def _create_azure_credential() -> TokenCredential:
    mode = _required_setting("AZURE_OPENAI_AUTH_MODE").lower()
    for name in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_AD_TOKEN"):
        if os.getenv(name):
            raise ValueError(f"Remove {name}; this application uses the explicitly selected Azure identity")

    if mode == "client-secret":
        return ClientSecretCredential(
            tenant_id=_required_setting("AZURE_TENANT_ID"),
            client_id=_required_setting("AZURE_CLIENT_ID"),
            client_secret=_required_setting("AZURE_CLIENT_SECRET"),
        )
    if mode == "managed-identity":
        client_id = _required_setting("AZURE_CLIENT_ID") if os.getenv("AZURE_CLIENT_ID") else None
        return ManagedIdentityCredential(client_id=client_id)
    if mode == "workload-identity":
        tenant_id = _required_setting("AZURE_TENANT_ID")
        client_id = _required_setting("AZURE_CLIENT_ID")
        token_file = _required_setting("AZURE_FEDERATED_TOKEN_FILE")
        if not Path(token_file).is_file():
            raise ValueError("AZURE_FEDERATED_TOKEN_FILE must refer to a projected token file")
        return WorkloadIdentityCredential(
            tenant_id=tenant_id, client_id=client_id, token_file_path=token_file
        )
    if mode == "azure-cli":
        return AzureCliCredential()
    raise ValueError(
        "AZURE_OPENAI_AUTH_MODE must be client-secret, managed-identity, "
        "workload-identity or azure-cli"
    )


class SemanticSearchTextEmbedding:
    """Handles semantic search operations using Azure OpenAI embeddings."""

    def __init__(self) -> None:
        """Initialize the semantic search tool with Azure OpenAI configuration."""
        # Azure OpenAI configuration
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        logger.info("AZURE_OPENAI_ENDPOINT = '%s'", self.endpoint)
        self.model_name = "text-embedding-3-small"
        self.deployment = os.getenv(
            "EMBEDDING_MODEL_DEPLOYMENT_NAME", "text-embedding-3-small"
        )

        # Check if Azure OpenAI endpoint is configured
        if not self.endpoint or self.endpoint == "<ENDPOINT_URL>":
            logger.warning(
                "Warning: AZURE_OPENAI_ENDPOINT not configured. Semantic search will not work."
            )
            self.openai_client = None
            return

        self.openai_client = self._setup_azure_openai_client()

    def _setup_azure_openai_client(self) -> AzureOpenAI:
        """Setup and return Azure OpenAI client with Azure AD authentication."""
        if not self.endpoint:
            raise ValueError("Azure OpenAI endpoint is not configured")

        api_version = "2024-02-01"

        logger.info("Using the explicitly selected Microsoft Entra identity for Azure OpenAI")
        token_provider = get_bearer_token_provider(
            _create_azure_credential(), "https://cognitiveservices.azure.com/.default"
        )

        return AzureOpenAI(
            api_version=api_version,
            azure_endpoint=self.endpoint,
            azure_ad_token_provider=token_provider,
        )

    def generate_query_embedding(self, query_text: str) -> Optional[List[float]]:
        """
        Generate embedding for the user's query text.

        Args:
            query_text: The user's product description query

        Returns:
            List of float values representing the embedding, or None if failed
        """
        if not self.openai_client:
            logger.error(
                "Azure OpenAI client not initialized. Cannot generate embeddings."
            )
            return None

        try:
            logger.info("Generating embedding for query: '%s'", query_text)

            # Generate embedding using Azure OpenAI
            response = self.openai_client.embeddings.create(
                input=[query_text], model=self.deployment
            )

            # Extract embedding from response
            embedding = response.data[0].embedding
            logger.info("✓ Generated embedding (dimension: %d)", len(embedding))
            return embedding

        except Exception as e:
            logger.error("Error generating embedding: %s", e)
            return None

    def is_available(self) -> bool:
        """Check if the semantic search functionality is available."""
        return self.openai_client is not None
