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
from typing import List, Optional

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import AzureOpenAI

# Configure basic logging to show INFO level messages
logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logger = logging.getLogger(__name__)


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

        # Initialize Azure OpenAI client
        try:
            self.openai_client = self._setup_azure_openai_client()
        except Exception as e:
            logger.error("Failed to initialize Azure OpenAI client: %s", e)
            self.openai_client = None

    def _setup_azure_openai_client(self) -> AzureOpenAI:
        """Setup and return Azure OpenAI client with Azure AD authentication."""
        if not self.endpoint:
            raise ValueError("Azure OpenAI endpoint is not configured")

        api_version = "2024-02-01"

        # Use DefaultAzureCredential which will use service principal env vars if available
        logger.info("Using Azure AD authentication for Azure OpenAI")
        token_provider = get_bearer_token_provider(
            DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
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
