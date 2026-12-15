#!/bin/sh
set -eu
cd "$(dirname "$0")"

case "${1:-}" in
    ""|--opencode) ;;
    *) echo "Usage: ./install.sh [--opencode]" >&2; exit 2 ;;
esac
if [ "${1:-}" = --opencode ] && ! command -v opencode >/dev/null; then
    echo "OpenCode CLI not found / 未找到 OpenCode 命令" >&2
    exit 1
fi

if ! /usr/bin/python3 -c 'import gi; gi.require_version("Atspi", "2.0"); from gi.repository import Atspi'; then
    echo "Ubuntu / Debian: sudo apt install python3-gi gir1.2-atspi-2.0 python3-venv" >&2
    exit 1
fi
if [ ! -x venv/bin/python ]; then
    /usr/bin/python3 -m venv venv
fi
venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
venv/bin/python -c 'from server import mcp; print(mcp.name, "OK")'
if [ "${1:-}" = --opencode ]; then
    opencode mcp add terminal_reader --global -- "$PWD/venv/bin/python" "$PWD/server.py"
else
    printf 'MCP stdio\ncommand: %s\nargs: %s\n' "$PWD/venv/bin/python" "$PWD/server.py"
fi
