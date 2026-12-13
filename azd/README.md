# Azure Developer CLI (azd) Quick Start

This directory is an **experimental deployment prototype**, not a verified one-command deployment of the retail sample. Start with the [recommended root setup path](../README.md#getting-started), which provisions AI resources and runs PostgreSQL and the MCP server locally through Docker Compose.

The azd templates describe Foundry resources, monitoring and a Container Apps environment, but do not provision or restore the retail PostgreSQL database. The example environment variable names also differ from those consumed by the application. Review and complete these integrations before attempting application deployment.

The prototype also exports an API key, which the shipped embedding provider does not use. A deployed application must explicitly configure `AZURE_OPENAI_AUTH_MODE` and the selected identity's prerequisites and resource permissions; see [embedding authentication](../README.md#embedding-api-and-authentication). These templates do not complete that identity wiring, and signing into `azd` on your host does not authenticate the application container.

## 🚀 Deploy with Azure Developer CLI

The sections below describe the prototype's intended workflow, not evidence that `azd up` succeeds end to end. Historical validation notes in this directory are not a current deployment result.

For hands-on learning, use [azd installation](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/installation.md), [your first deployment](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-01-foundation/first-project.md), [environment configuration](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/configuration.md) and [authentication and managed identity](https://github.com/microsoft/AZD-for-beginners/blob/main/docs/chapter-03-configuration/authsecurity.md).

### Prerequisites

1. **Install Azure Developer CLI**:
   ```bash
   # Windows (winget)
   winget install microsoft.azurecli
   winget install Microsoft.AzureDeveloperCLI
   
   # macOS (brew)
   brew install azure-cli
   brew install azd
   
   # Linux
   curl -fsSL https://aka.ms/install-azd.sh | bash
   ```

2. **Login to Azure**:
   ```bash
   az login
   azd auth login
   ```

### 🎯 One-Command Deployment

> **Prototype only:** Do not treat this block as the recommended setup for the retail sample. Azure resources incur charges; confirm model lifecycle, regional support, quota and a dedicated disposable environment before any deployment.

```bash
# Navigate to azd folder
cd azd

# Initialize new environment (first time only)
azd env new <your-environment-name>

# Set your preferred Azure location
azd env set AZURE_LOCATION westus

# Prototype workflow: database integration is not supplied
azd up
```

### 🔧 Development Workflow

```bash
# Deploy only infrastructure changes
azd provision

# Deploy only application changes  
azd deploy

# View deployed resources
azd show

# View environment variables
azd env get-values

# Delete only resources belonging to the confirmed disposable azd environment
azd down --force --purge
```

Verify that the resource group was deleted. Never use cleanup commands against a shared environment, and follow the [root cleanup checklist](../README.md#clean-up) for separately created resources and identities.

### 📦 What Gets Deployed

#### **Infrastructure**
- Resource Group
- Log Analytics Workspace  
- Application Insights
- Azure AI Services (with OpenAI models)
- Container App Environment

#### **Application**
- Intended MCP Server Container App definition; not a verified running database-backed application
- Application environment wiring still needs to match `mcp_server/config.py` and the embedding provider
- Database provisioning, seed restoration and real MCP tool calls require separate implementation and validation

### 🌍 Environment Variables

After deployment, these variables are automatically available:

```bash
AZURE_RESOURCE_GROUP       # Resource group name
AZURE_LOCATION             # Deployment region
AZURE_OPENAI_ENDPOINT      # AI Services endpoint
AZURE_OPENAI_API_KEY       # AI Services key
AZURE_OPENAI_DEPLOYMENT_NAME # GPT model name
AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME # Embedding model name
APPLICATIONINSIGHTS_CONNECTION_STRING  # Monitoring connection
```

### 🔍 Monitoring & Management

- **Azure Portal**: View all resources in your resource group
- **Application Insights**: Monitor application performance and logs
- **Container Apps**: View application logs and metrics
- **AI Studio**: Manage OpenAI model deployments

### 📋 Troubleshooting

#### **Common Issues**

1. **Location not supported**:
   ```bash
   azd env set AZURE_LOCATION eastus2
   ```

2. **Resource quotas exceeded**:
   - Check your subscription limits in Azure Portal
   - Try a different region

3. **Authentication issues**:
   ```bash
   azd auth login --use-device-code
   ```

4. **View deployment logs**:
   ```bash
   azd show --output json
   ```

### 🔄 Alternative: Manual Deployment

If you prefer manual deployment, you can still use the infrastructure in the `/infra` folder:

```bash
cd ../infra
./deploy.ps1  # Windows
./deploy.sh   # macOS/Linux
```

### 📚 Learn More

- [Azure Developer CLI Documentation](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/)
- [Container Apps Documentation](https://learn.microsoft.com/en-us/azure/container-apps/)
- [Azure AI Services Documentation](https://learn.microsoft.com/en-us/azure/ai-services/)