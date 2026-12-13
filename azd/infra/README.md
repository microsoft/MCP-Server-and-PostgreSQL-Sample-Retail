# Infrastructure Templates

> **Prototype documentation:** This page describes an experimental deployment path or a historical validation exercise, not a current end-to-end test result. Start with the [azd route's current limitations](../README.md). Do not infer that the retail database, seed restore or MCP tool calls have been validated in Azure.

> **Cost and cleanup:** Use only a dedicated disposable resource group. Review the [cleanup checklist](../../README.md#clean-up) and, for resources created by your own azd environment, use `azd down --force --purge` only after confirming its target.

This folder contains the infrastructure deployment templates for the MCP Retail Analytics project.

## 📁 Files Overview

| File | Description | Use Case |
|------|-------------|----------|
| `azuredeploy.json` | **ARM template** - Complete subscription-scoped deployment | Recommended for all deployments |
| `azuredeploy.parameters.json` | **ARM parameters** - Static configuration values | Used with `azuredeploy.json` |
| `ARM-DEPLOYMENT.md` | **ARM deployment guide** - Detailed instructions | Complete deployment documentation |
| `README.md` | **This file** - Infrastructure overview | Quick reference |

## 🚀 Deployment Options

### Option 1: Azure CLI (Recommended)
Complete deployment with resource group creation:
```bash
az deployment sub create \
  --location westus \
  --template-file azuredeploy.json \
  --parameters @azuredeploy.parameters.json \
  --parameters resourcePrefix=mcpretail uniqueSuffix=demo
```

### Option 2: PowerShell
```powershell
New-AzSubscriptionDeployment `
  -Location "westus" `
  -TemplateFile "azuredeploy.json" `
  -TemplateParameterFile "azuredeploy.parameters.json" `
  -resourcePrefix "mcpretail" `
  -uniqueSuffix "demo"
```

### Option 3: Azure Portal
1. Navigate to [Azure Portal](https://portal.azure.com)
2. Search for "Deploy a custom template"
3. Upload `azuredeploy.json`
4. Configure parameters and deploy

## 🏗️ Infrastructure Components

The ARM template deploys the following infrastructure:

- **Resource Group**: Container for all resources with consistent naming
- **Log Analytics Workspace**: Central logging and monitoring (30-day retention)
- **Application Insights**: Application performance monitoring integrated with Log Analytics
- **Azure AI Services**: Multi-service AI hub (S0 tier) with managed identity
- **OpenAI Models**:
  - `gpt-6.1-sol` (120 capacity) - Chat and completion model
  - `text-embedding-3-small` (50 capacity) - Text embeddings for semantic search

## 🔧 Template Configuration

### Parameters
The ARM template accepts the following customizable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `resourcePrefix` | `mcpretail` | Prefix for all resource names |
| `location` | `westus` | Azure region for deployment |
| `uniqueSuffix` | Auto-generated | 4-character unique identifier |
| `aiProjectFriendlyName` | `MCP Retail Analytics Project` | Display name |
| `gptModelCapacity` | `120` | GPT model token capacity |
| `embeddingModelCapacity` | `50` | Embedding model capacity |

### Resource Naming Convention
All resources follow the pattern: `{type}-{resourcePrefix}-{uniqueSuffix}`

Examples:
- Resource Group: `rg-mcpretail-demo`
- AI Service: `fdy-mcpretail-demo`
- Application Insights: `appi-mcpretail-demo`

## 🔍 Template Validation

### Validate Before Deployment
```bash
az deployment sub validate \
  --location westus \
  --template-file azuredeploy.json \
  --parameters @azuredeploy.parameters.json
```

### Check Deployment Status
```bash
az deployment sub list --output table
```

## 💰 Cost Estimation

There is no verified monthly estimate for this prototype. Model deployment capacity is a throughput setting, not a monthly token allowance. The chat model is not used by the sample's four MCP tools, and its pricing is not comparable to the previous small-model estimate.

Check [Azure OpenAI pricing](https://azure.microsoft.com/en-us/pricing/details/azure-openai/), quota, monitoring ingestion and retention charges for your region and expected usage. Configure a budget before deployment and remove disposable resources when finished. Recheck exact model versions against the [official lifecycle schedule](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule); a retirement date does not establish a separate deprecation date.

## 📚 Additional Resources

- [ARM-DEPLOYMENT.md](./ARM-DEPLOYMENT.md) - Detailed deployment guide with troubleshooting
- [ARM Template Documentation](https://learn.microsoft.com/en-us/azure/azure-resource-manager/templates/)
- [Azure AI Services Documentation](https://learn.microsoft.com/en-us/azure/cognitive-services/)

## 🆘 Quick Troubleshooting

### Common Issues
- **Authentication**: Run `az login` to authenticate
- **Quota Limits**: Check OpenAI model availability in target region
- **Naming Conflicts**: Use a different `uniqueSuffix` parameter
- **Permissions**: Ensure account has Contributor role on subscription

### Get Help
- See [ARM-DEPLOYMENT.md](./ARM-DEPLOYMENT.md) for detailed troubleshooting
- Check deployment logs in Azure Portal
- Visit [GitHub Issues](https://github.com/microsoft/MCP-Server-and-PostgreSQL-Sample-Retail/issues)

---

For complete project setup, see the [main README](../../README.md) or [project walkthrough](../../walkthrough/README.md).