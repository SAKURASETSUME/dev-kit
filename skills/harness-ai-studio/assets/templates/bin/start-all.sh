#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/env.sh"

echo "Harness project root: $HARNESS_PROJECT_ROOT"
echo "Log directory: $HARNESS_LOG_DIR"
echo "Startup order: {{STARTUP_ORDER}}"
echo "Configure project-specific start commands in bin/start-all.sh before using it."
