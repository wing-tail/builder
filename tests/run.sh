#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

step() {
    echo ""
    echo "=== $1 ==="
}

step "syntax check"
ansible-playbook --syntax-check mac.yml ubuntu.yml

step "ansible-lint"
ansible-lint --offline

step "shellcheck"
shellcheck roles/claude/files/*.sh tests/*.sh

step "pytest"
pytest

echo ""
echo "All checks passed."
