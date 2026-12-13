FROM python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# An optional pip_config BuildKit secret overrides the normal public pip defaults.
COPY requirements.lock.txt .
RUN --mount=type=secret,id=pip_config python - <<'PY'
import configparser
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

env = dict(os.environ)
private_values = []
config_path = Path("/run/secrets/pip_config")
if config_path.exists():
    env["PIP_CONFIG_FILE"] = str(config_path)
    config = configparser.RawConfigParser()
    try:
        config.read(config_path)
    except configparser.Error:
        raise SystemExit("Invalid optional pip configuration") from None
    for section in config.sections():
        for key in ("index-url", "extra-index-url"):
            for value in config.get(section, key, fallback="").split():
                url = urlsplit(value)
                private_values.extend((value, url.hostname, url.username, url.password))
                private_values.extend(unquote(part) for part in (url.username, url.password) if part)

def run(command):
    result = subprocess.run(command, env=env, capture_output=True, text=True)
    for output in (result.stdout, result.stderr):
        output = re.sub(r"https?://[^\s<>\"']+", "[package-source-url]", output)
        for value in private_values:
            if value and len(value) > 3:
                output = output.replace(value, "[package-source-value]")
        print(output, end="")
    if result.returncode:
        raise SystemExit(result.returncode)

run([sys.executable, "-m", "pip", "install", "--no-cache-dir", "--require-hashes", "-r", "requirements.lock.txt"])
run([sys.executable, "-m", "venv", "/opt/azure-cli"])
run(["/opt/azure-cli/bin/pip", "install", "--no-cache-dir", "azure-cli==2.94.1"])
os.symlink("/opt/azure-cli/bin/az", "/usr/local/bin/az")
run(["az", "--version"])
PY

# App code
COPY mcp_server/ /app/mcp_server/

EXPOSE 8000
ENV PORT=8000 \
    AZURE_EXTENSION_USE_DYNAMIC_INSTALL=yes_without_prompt

# Add a health check to periodically verify the container's health
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 CMD python -m mcp_server.health_check || exit 1

CMD ["python", "-m", "mcp_server.sales_analysis"]