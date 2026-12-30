#!/usr/bin/env python3
"""Refresh the skill's Claude Code snapshot from this machine's live setup.

Copies into ~/.config/setup-personal-agent/claude/: settings.json, settings.local.json,
CLAUDE.md, statusline.sh, agents/, commands/, hooks/, and the global MCP
servers from ~/.claude.json with header values redacted.
Keep this private: settings, hooks and URLs may contain secrets.
"""
import json, os, shutil, sys

HOME = os.path.expanduser("~")
CL = os.path.join(HOME, ".claude")
OUT = os.path.expanduser('~/.config/setup-personal-agent/claude')
REDACT = "<REDACTED: set on this machine>"
FILES = ["settings.json", "settings.local.json", "CLAUDE.md", "statusline.sh"]
DIRS = ["agents", "commands", "hooks"]


def write_if_changed(path, data):
    old = open(path, "rb").read() if os.path.exists(path) else None
    if old != data:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(data)
        print(("updated " if old is not None else "added ") + os.path.relpath(path, OUT))


def main():
    os.umask(0o077)
    if not os.path.isfile(os.path.join(HOME, '.claude.json')):
        sys.exit('Missing ~/.claude.json; snapshot unchanged')
    for f in FILES:
        src = os.path.join(CL, f)
        if os.path.exists(src):
            write_if_changed(os.path.join(OUT, f), open(src, "rb").read())
    for d in DIRS:
        src = os.path.join(CL, d)
        if not os.path.isdir(src):
            continue
        live = set()
        for name in sorted(os.listdir(src)):
            p = os.path.join(src, name)
            if os.path.isfile(p) and not name.startswith("."):
                live.add(name)
                write_if_changed(os.path.join(OUT, d, name), open(p, "rb").read())
        snap = os.path.join(OUT, d)
        for name in os.listdir(snap) if os.path.isdir(snap) else []:
            if name not in live:
                os.remove(os.path.join(snap, name))
                print(f"removed {d}/{name}")

    servers = json.load(open(os.path.join(HOME, ".claude.json"))).get("mcpServers", {})
    clean = {}
    for name, cfg in servers.items():
        cfg = json.loads(json.dumps(cfg))
        for key in ("headers", "env"):
            if key in cfg:
                cfg[key] = {k: REDACT for k in cfg[key]}
        clean[name] = cfg
    write_if_changed(os.path.join(OUT, "mcp-servers.json"),
                     (json.dumps(clean, indent=2) + "\n").encode())
    print("snapshot done:", os.path.abspath(OUT))


if __name__ == "__main__":
    sys.exit(main())
