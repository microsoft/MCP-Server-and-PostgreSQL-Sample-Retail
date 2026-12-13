# Environment Setup

Build on the previous lesson at your own pace. Allow approximately **45 minutes** for this module; the thirteen modules total **780 minutes (13 hours)** before setup and troubleshooting.

Use the [repository setup guide](../../README.md#getting-started) to run the shipped sample. The extended code and configuration blocks in this lesson are **illustrative design exercises**, not a tested replacement for the checked-in implementation; some omit supporting code or refer to proposed files. Do not copy them over the source files or treat them as evidence of production readiness.

> **Cost and cleanup:** Any Azure deployment in an exercise can incur charges. Use only a dedicated disposable resource group in your chosen subscription, and follow the [cleanup checklist](../../README.md#clean-up). Architecture, security and monitoring examples below are not deployed automatically by this repository.

## 🎯 What This Module Covers

Use the checked-in setup files for the running sample. The command examples below have been compared with repository paths and configuration, but have not been executed for every operating system. Follow the relevant vendor's current installation instructions if an OS package or prerequisite is unavailable.

Docker Desktop includes Compose; on Linux, confirm that your Docker installation supplies the Compose plugin with `docker compose version`. Python 3.11 is optional for host-side development, and its package names vary by distribution. JSON support is built into VS Code; the Python extension command below is only needed for Python development.

This hands-on module guides you through setting up a complete development environment for building MCP servers with PostgreSQL integration. You'll configure all necessary tools, deploy Azure resources, and validate your setup before proceeding with implementation.

## Overview

A proper development environment is crucial for successful MCP server development. This module provides step-by-step instructions for setting up Docker, Azure services, development tools, and validating that everything works correctly together.

By the end of this module, you'll have a fully functional development environment ready for building the Zava Retail MCP server.

## Learning Objectives

By the end of this module, you will be able to:

- **Install and configure** all required development tools
- **Deploy Azure resources** needed for the MCP server
- **Set up Docker containers** for PostgreSQL and the MCP server
- **Validate** your environment setup with test connections
- **Troubleshoot** common setup issues and configuration problems
- **Understand** the development workflow and file structure

## 📋 Prerequisites Check

Before starting, ensure you have:

### Required Knowledge
- Basic command line usage (Windows Command Prompt/PowerShell)
- Understanding of environment variables
- Familiarity with Git version control
- Basic Docker concepts (containers, images, volumes)

### System Requirements
- **Operating System**: Windows 10/11, macOS, or Linux
- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: At least 10GB free space
- **Network**: Internet connection for downloads and Azure deployment

### Account Requirements
- **Azure Subscription**: Model quota and deployment permissions are required; a free subscription does not guarantee model access or sufficient quota
- **GitHub Account**: For repository access
- **Docker Hub Account**: (Optional) For custom image publishing

## 🛠️ Tool Installation

### 1. Install Docker Desktop

Docker provides the containerized environment for our development setup.

#### Windows Installation

1. **Download Docker Desktop**:
   ```powershell
   # Visit https://desktop.docker.com/win/stable/Docker%20Desktop%20Installer.exe
   # Or use Windows Package Manager
   winget install Docker.DockerDesktop
   ```

2. **Install and Configure**:
   - Run the installer as Administrator
   - Enable WSL 2 integration when prompted
   - Restart your computer when installation completes

3. **Verify Installation**:
   ```powershell
   docker --version
   docker compose --version
   ```

#### macOS Installation

1. **Download and Install**:
   ```bash
   # Download from https://desktop.docker.com/mac/stable/Docker.dmg
   # Or use Homebrew
   brew install --cask docker
   ```

2. **Start Docker Desktop**:
   - Launch Docker Desktop from Applications
   - Complete the initial setup wizard

3. **Verify Installation**:
   ```bash
   docker --version
   docker compose --version
   ```

#### Linux Installation

1. **Install Docker Engine**:
   ```bash
   # Ubuntu/Debian
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker $USER
   
   # Log out and back in for group changes to take effect
   ```

2. **Install Docker Compose**:
   ```bash
   docker compose version
   ```

### 2. Install Azure CLI

The Azure CLI enables Azure resource deployment and management.

#### Windows Installation

```powershell
# Using Windows Package Manager
winget install Microsoft.AzureCLI

# Or download MSI from: https://aka.ms/installazurecliwindows
```

#### macOS Installation

```bash
# Using Homebrew
brew install azure-cli

# Or using installer
curl -L https://aka.ms/InstallAzureCli | bash
```

#### Linux Installation

```bash
# Ubuntu/Debian
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# RHEL/CentOS
sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc
sudo dnf install azure-cli
```

#### Verify and Authenticate

```bash
# Check installation
az version

# Login to Azure
az login

# Set default subscription (if you have multiple)
az account list --output table
az account set --subscription "Your-Subscription-Name"
```

### 3. Install Git

Git is required for cloning the repository and version control.

#### Windows

```powershell
# Using Windows Package Manager
winget install Git.Git

# Or download from: https://git-scm.com/download/win
```

#### macOS

```bash
# Git is usually pre-installed, but you can update via Homebrew
brew install git
```

#### Linux

```bash
# Ubuntu/Debian
sudo apt update && sudo apt install git

# RHEL/CentOS
sudo dnf install git
```

### 4. Install VS Code

Visual Studio Code provides the integrated development environment with MCP support.

#### Installation

Choose the command for your operating system; these are alternatives, not a single script.

```text
# Windows
winget install Microsoft.VisualStudioCode

# macOS
brew install --cask visual-studio-code

# Linux (Ubuntu/Debian)
sudo snap install code --classic
```

#### Required Extensions

Install these VS Code extensions:

```bash
# Install via command line
code --install-extension ms-python.python
```

Or install through VS Code:
1. Open VS Code
2. Go to Extensions (Ctrl+Shift+X)
3. Install:
   - **Python** (Microsoft)
   - **Docker** (Microsoft)
   - **Azure Account** (Microsoft)
   - **JSON** (Microsoft)

### 5. Install Python

Python 3.11 is required for MCP server development.

#### Windows

```powershell
# Using Windows Package Manager
winget install Python.Python.3.11

# Or download from: https://www.python.org/downloads/
```

#### macOS

```bash
# Using Homebrew
brew install python@3.11
```

#### Linux

```bash
# Check whether the required optional host interpreter is already available
python3.11 --version
```

#### Verify Installation

```bash
python --version  # Should show Python 3.11.x
pip --version      # Should show pip version
```

## 🚀 Project Setup

### 1. Clone the Repository

```bash
# Clone the main repository
git clone https://github.com/microsoft/MCP-Server-and-PostgreSQL-Sample-Retail.git

# Navigate to the project directory
cd MCP-Server-and-PostgreSQL-Sample-Retail

# Verify repository structure
ls -la
```

### 2. Create Python Virtual Environment

Create an isolated environment only if you are developing the host-side Python process. Check that `python --version` reports Python 3.11 before creating it; the container-only route does not require this step.

```bash
python -m venv mcp-env
```

Choose **one** activation command for your shell. In Windows PowerShell, use:

```powershell
.\mcp-env\Scripts\Activate.ps1
```

In macOS or Linux Bash, use:

```bash
source mcp-env/bin/activate
```

Follow your organisation's script-execution policy if PowerShell blocks activation; do not disable that policy to follow a lesson. The next step installs the checked-in dependency lock into the selected environment.

### 3. Install Python Dependencies

```bash
# Install development dependencies
python -m pip install --require-hashes -r requirements.lock.txt

# Verify the official SDK import and dependency consistency
python -c "from mcp.server.fastmcp import FastMCP; import asyncpg"
python -m pip check
```

## ☁️ Azure Resource Deployment

### 1. Understand Resource Requirements

Our MCP server requires these Azure resources:

| **Resource** | **Purpose** | **Cost consideration** |
|--------------|-------------|-------------------|
| **Microsoft Foundry** | AI model hosting and management | Charges depend on the deployed services and usage |
| **OpenAI Deployment** | Text embedding model (`text-embedding-3-small`) | Check model and deployment-type pricing for your region |
| **Application Insights** | Monitoring and telemetry | Ingestion and retention can incur charges |
| **Resource Group** | Resource organisation | The group is a container; resources inside it can incur charges |

### 2. Deploy Azure Resources

#### Option A: Automated Deployment (Recommended)

```bash
# Navigate to infrastructure directory
cd infra

# Windows PowerShell: run this script only
# .\deploy.ps1
# macOS/Linux Bash: run this script only
bash ./deploy.sh
# Return to the root before Docker Compose commands
cd ..
```

The deployment script will:
1. Create a unique resource group
2. Deploy Microsoft Foundry resources
3. Deploy the text-embedding-3-small model
4. Configure Application Insights
5. Create a service principal for authentication
6. Generate `.env` file with configuration

#### Alternative infrastructure designs

The checked-in `infra/main.bicep` has **subscription** scope. Do not pass it to `az deployment group create`, and do not switch deployment routes just because a script reports a quota or permission error.

Use the [root deployment instructions](../../README.md#deploy-azure-resources) for the recommended route. The separate [azd prototype](../../azd/README.md) is not a verified replacement for deploying the full database-backed sample.

### 3. Verify Azure Deployment

```bash
# Check resource group
az group show --name $RESOURCE_GROUP --output table

# List deployed resources
az resource list --resource-group $RESOURCE_GROUP --output table

# Test AI service
az cognitiveservices account show \
  --name "your-ai-service-name" \
  --resource-group $RESOURCE_GROUP
```

### 4. Configure Environment Variables

After deployment, you should have a `.env` file. Verify it contains:

```dotenv
# .env file contents
AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com/
EMBEDDING_MODEL_DEPLOYMENT_NAME=text-embedding-3-small
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_TENANT_ID=your-tenant-id
APPLICATIONINSIGHTS_CONNECTION_STRING=InstrumentationKey=your-key;...

# Database configuration (for development)
POSTGRES_DB_HOST=pg17
POSTGRES_DB_PORT=5432
POSTGRES_DB=zava
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your-secure-password
```

## 🐳 Docker Environment Setup

### 1. Understand Docker Composition

Open the checked-in `docker-compose.yml` rather than creating a second Compose file from a shortened example. It defines service `postgres` (container `pg17`) with pgvector for PostgreSQL 17 and service `mcp_server`, plus the `postgres_data` named volume.

The file also contains startup dependencies, health-check definitions, environment loading and backup/init mounts that a short overview can easily omit. Run the root file unchanged for the sample; an illustrative YAML fragment is not a replacement for it.

### 2. Start the Development Environment

```bash
# Ensure you're in the project root directory
cd /path/to/MCP-Server-and-PostgreSQL-Sample-Retail

# Start the services
docker compose up -d

# Check service status
docker compose ps

# View logs
docker compose logs -f
```

### 3. Verify Database Setup

```bash
# Connect to PostgreSQL container
docker compose exec postgres psql -U postgres -d zava

# Check database structure
\dt retail.*

# Verify sample data
SELECT COUNT(*) FROM retail.stores;
SELECT COUNT(*) FROM retail.products;
SELECT COUNT(*) FROM retail.orders;

# Exit PostgreSQL
\q
```

### 4. Test MCP Server

```bash
# Check the Compose process state and startup logs
docker compose ps
docker compose logs --tail 50 mcp_server
```

The shipped application does not define `/health` or `/health/detailed` routes. Use a real MCP client, such as VS Code, for protocol-level validation: a bare JSON POST without MCP initialisation and JSON-RPC fields is not a tool-call smoke test.

## 🔧 VS Code Configuration

### 1. Configure MCP Integration

Create VS Code MCP configuration:

```jsonc
// .vscode/mcp.json
{
    "servers": {
        "zava-sales-analysis-headoffice": {
            "url": "http://127.0.0.1:8000/mcp",
            "type": "http",
            "headers": {"x-rls-user-id": "00000000-0000-0000-0000-000000000000"}
        },
        "zava-sales-analysis-seattle": {
            "url": "http://127.0.0.1:8000/mcp",
            "type": "http",
            "headers": {"x-rls-user-id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"}
        },
        "zava-sales-analysis-redmond": {
            "url": "http://127.0.0.1:8000/mcp",
            "type": "http",
            "headers": {"x-rls-user-id": "e7f8a9b0-c1d2-3e4f-5678-90abcdef1234"}
        }
    },
    "inputs": []
}
```

### 2. Configure Python Environment

If you are developing the optional host-side Python process, use **Python: Select Interpreter** to choose your Python 3.11 virtual environment. Container-only users do not need a local interpreter.

The following optional workspace settings only hide generated files. They do not install a formatter or configure test discovery. Review the testing strategy and missing prerequisites in [Module 08](../08-Testing/README.md#overview), and add development tools deliberately rather than copying retired `python.linting.*` or `python.formatting.provider` settings.

```json
{
    "files.exclude": {
        "**/__pycache__": true,
        "**/.pytest_cache": true,
        "**/mcp-env": true
    }
}
```

### 3. Test VS Code Integration

1. **Open the project in VS Code**:
   ```bash
   code .
   ```

2. **Open AI Chat**:
   - Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS)
   - Open Copilot Chat using the current VS Code Chat command

3. **Test MCP Server Connection**:
   - Start the chosen connection with **MCP: List Servers**, then enable its tools in Chat's tool picker
   - Ask: "What tables are available in the database?"
   - You should receive a response listing the retail database tables

## ✅ Environment Validation

### 1. Comprehensive System Check

Begin with small checks so you can identify which component needs attention. These commands inspect the Compose processes and logs; they do not prove that the database is isolated correctly or that an MCP tool call succeeds.

```bash
docker compose ps
docker compose logs --tail 50 postgres mcp_server
```

For protocol validation, connect VS Code as described above, initialise the chosen MCP connection and call a tool. The shipped server has no `/health` HTTP route, and this repository does not include a comprehensive `validate_setup.py` script. Do not treat a container's reported health status as an end-to-end acceptance result.

### 2. Manual Validation Checklist

**✅ Basic Tools**
- [ ] Docker version 20.10+ installed and running
- [ ] Azure CLI 2.40+ installed and authenticated
- [ ] Python 3.11 with pip installed
- [ ] Git 2.30+ installed
- [ ] VS Code with required extensions

**✅ Azure Resources**
- [ ] Resource group created successfully
- [ ] AI Foundry project deployed
- [ ] OpenAI text-embedding-3-small model deployed
- [ ] Application Insights configured
- [ ] Service principal created with proper permissions

**✅ Environment Configuration**
- [ ] `.env` file created with all required variables
- [ ] Azure credentials working (test with `az account show`)
- [ ] PostgreSQL container running and accessible
- [ ] Sample data loaded in database

**✅ VS Code Integration**
- [ ] `.vscode/mcp.json` configured
- [ ] Python interpreter set to virtual environment
- [ ] MCP servers appear in AI Chat
- [ ] Can execute test queries through AI Chat

## 🛠️ Troubleshooting Common Issues

### Docker Issues

**Problem**: Docker containers won't start
```bash
# Check Docker service status
docker info

# Check available resources
docker system df

# Inspect only this project's recent service logs
docker compose logs --tail 50 postgres mcp_server
```

**Problem**: PostgreSQL connection fails
```bash
# Check container logs
docker compose logs postgres

# Verify container is healthy
docker compose ps

# Test direct connection
docker compose exec postgres psql -U postgres -d zava -c "SELECT 1;"
```

### Azure Deployment Issues

**Problem**: Azure deployment fails
```bash
# Check Azure CLI authentication
az account show

# Verify subscription permissions
az role assignment list --assignee $(az account show --query user.name -o tsv)

# Inspect provider registration; registration changes belong to your administrator
az provider show --namespace Microsoft.CognitiveServices --query registrationState -o tsv
az provider show --namespace Microsoft.Insights --query registrationState -o tsv
```

**Problem**: AI service authentication fails

The CLI's current account and the application's Entra identity are separate checks. Values in `.env` are not automatically exported into your terminal. Do not copy a client secret into an `az login` command to diagnose the application.

```bash
# Inspect the current CLI context without changing it
az account show --query "{subscription:name,tenant:tenantId}"

# Inspect resources visible to that CLI identity
az cognitiveservices account list --query "[].{Name:name,Kind:kind,Location:location}"
```

For the application, compare the private environment values with the deployment outputs and confirm its identity has the required role on the selected resource. Resource visibility through the CLI does not prove that the application's embedding request will authenticate.

### Python Environment Issues

**Problem**: Package installation fails
```bash
# Check the selected interpreter and its installed dependency consistency
python --version
python -m pip --version
python -m pip check

# If dependencies are missing, use the repository's locked requirements
python -m pip install --require-hashes -r requirements.lock.txt
```

**Problem**: VS Code can't find Python interpreter
```bash
# In macOS/Linux Bash, inspect and activate the intended interpreter
command -v python
source mcp-env/bin/activate
code .
```

In Windows PowerShell, use the corresponding commands instead:

```powershell
Get-Command python
.\mcp-env\Scripts\Activate.ps1
code .
```

## 🎯 Key Takeaways

After completing this module, you should have:

✅ **Complete Development Environment**: All tools installed and configured  
✅ **Azure Resources Deployed**: AI services and supporting infrastructure  
✅ **Docker Environment Running**: PostgreSQL and MCP server containers  
✅ **VS Code Integration**: MCP servers configured and accessible  
✅ **Validated Setup**: All components tested and working together  
✅ **Troubleshooting Knowledge**: Common issues and solutions  

## 🚀 What's Next

With your environment ready, continue to **[Module 04: Database Design and Schema](../04-Database/README.md)** to:

- Explore the retail database schema in detail
- Understand multi-tenant data modeling
- Learn about Row Level Security implementation
- Work with sample retail data

## 📚 Additional Resources

### Development Tools
- [Docker Documentation](https://docs.docker.com/) - Complete Docker reference
- [Azure CLI Reference](https://learn.microsoft.com/en-us/cli/azure/) - Azure CLI commands
- [VS Code Documentation](https://code.visualstudio.com/docs) - Editor configuration and extensions

### Azure Services
- [Microsoft Foundry Documentation](https://learn.microsoft.com/en-us/azure/foundry/) - AI service configuration
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/cognitive-services/openai/) - AI model deployment
- [Application Insights](https://learn.microsoft.com/en-us/azure/azure-monitor/app/app-insights-overview) - Monitoring setup

### Python Development
- [Python Virtual Environments](https://docs.python.org/3/tutorial/venv.html) - Environment management
- [AsyncIO Documentation](https://docs.python.org/3/library/asyncio.html) - Async programming patterns
- [FastAPI Documentation](https://fastapi.tiangolo.com/) - Web framework patterns

---

**Next**: Environment ready? Continue with [Module 04: Database Design and Schema](../04-Database/README.md)