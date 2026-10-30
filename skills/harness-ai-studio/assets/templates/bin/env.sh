#!/usr/bin/env bash
set -euo pipefail

HARNESS_PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export HARNESS_PROJECT_ROOT
export HARNESS_LOG_DIR="${HARNESS_LOG_DIR:-$HARNESS_PROJECT_ROOT/logs}"
mkdir -p "$HARNESS_LOG_DIR"

if [[ -n "{{JAVA_HOME}}" ]]; then
  export JAVA_HOME="{{JAVA_HOME}}"
  export PATH="$JAVA_HOME/bin:$PATH"
fi

export REGISTRY_ADDR="${REGISTRY_ADDR:-{{REGISTRY_ADDR}}}"
