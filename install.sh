#!/usr/bin/env bash
# Instala secretscan como pre-commit hook en el repo git actual (o el que se pase como argumento).
set -e

TARGET_REPO="${1:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

GIT_DIR="$(git -C "$TARGET_REPO" rev-parse --git-dir)"
HOOKS_DIR="$(cd "$TARGET_REPO/$GIT_DIR" && pwd)/hooks"

cat > "$HOOKS_DIR/pre-commit" <<EOF
#!/usr/bin/env bash
# Instalado por secretscan/install.sh -- NO editar a mano.
export PYTHONPATH="$SCRIPT_DIR:\$PYTHONPATH"
REPO_ROOT="\$(git rev-parse --show-toplevel)"
python3 -m secretscan.cli --repo "\$REPO_ROOT" scan
exit \$?
EOF

chmod +x "$HOOKS_DIR/pre-commit"

echo "Hook instalado en $HOOKS_DIR/pre-commit"
echo "Probalo con: cd $TARGET_REPO && git add . && git commit -m 'test'"
