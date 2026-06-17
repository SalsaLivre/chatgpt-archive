#!/usr/bin/env bash
#
# ship.sh — uniform entry point shared by every ~/projects app:
#
#     ./ship.sh "what changed"
#
# Validates the Python, commits, and pushes. Conversation data (*.md, the search
# index) stays gitignored — only code ships. After adding new conversations,
# rebuild the index first:  python3 build_index.py
#
set -euo pipefail
cd "$(dirname "$0")"
MSG="${1:?Usage: ./ship.sh \"what changed\"}"

python3 -c "import ast; [ast.parse(open(f).read()) for f in ('serve.py', 'build_index.py')]"
echo "  ok — Python parses"

git add -A
git -c user.name="Salsa Livre" -c user.email="salsalivre@gmail.com" \
    commit -m "$MSG

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>" || echo "  (nothing new to commit)"
git push origin main
echo "✓ shipped on main"
