#!/usr/bin/env python3
"""Apply the skill's Claude Code snapshot (private local directory) to ~/.claude.

Usage: apply_claude.py [--dry-run] [--home DIR]

- settings.json, settings.local.json: deep merge. Objects merge, snapshot
  scalars win, lists union, keys only on this machine survive.
- CLAUDE.md, statusline.sh, agents/, commands/, hooks/: install missing
  files; replace differing ones. Files only on this machine are kept.
- ~/.claude.json mcpServers: add servers this machine lacks; never touch
  existing ones. Redacted header/env values are left out and reported as
  needing a key.
Every changed file is backed up to <file>.bak-<timestamp> first. A second
run with nothing to change writes nothing.
"""
import argparse, json, os, shutil, sys, time

SNAP = os.path.expanduser('~/.config/setup-personal-agent/claude')
REDACT = "<REDACTED: set on this machine>"
STAMP = time.strftime("%Y%m%d%H%M%S")


def merge(base, snap, path, changes):
    for k, v in snap.items():
        p = f"{path}.{k}" if path else k
        if k not in base:
            base[k] = v
            changes.append(f"+ {p}")
        elif isinstance(base[k], dict) and isinstance(v, dict):
            merge(base[k], v, p, changes)
        elif isinstance(base[k], list) and isinstance(v, list):
            added = [x for x in v if x not in base[k]]
            if added:
                base[k] = base[k] + added
                changes.append(f"+ {p}: {len(added)} item(s)")
        elif base[k] != v:
            changes.append(f"~ {p}")
            base[k] = v


def backup(path):
    if os.path.exists(path):
        shutil.copy2(path, f"{path}.bak-{STAMP}")


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2)
    json.load(open(tmp))  # validate before replacing
    os.replace(tmp, path)


def apply_json(name, target, dry):
    src = os.path.join(SNAP, name)
    if not os.path.exists(src):
        return
    current = json.load(open(target)) if os.path.exists(target) else {}
    merged, changes = json.loads(json.dumps(current)), []
    merge(merged, json.load(open(src)), "", changes)
    if not changes:
        print(f"{name}: matches")
        return
    print(f"{name}: {'would change' if dry else 'updated'}\n  " + "\n  ".join(changes))
    if not dry:
        backup(target)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        save_json(target, merged)


def apply_file(rel, target, dry):
    src = os.path.join(SNAP, rel)
    new = open(src, "rb").read()
    if os.path.exists(target) and open(target, "rb").read() == new:
        return False
    verb = "replace" if os.path.exists(target) else "install"
    print(f"{rel}: {'would ' + verb if dry else verb + 'd'}")
    if not dry:
        backup(target)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(src, target)
        if target.endswith(".sh"):
            os.chmod(target, 0o755)
    return True


def apply_mcp(claude_json, dry):
    src = os.path.join(SNAP, "mcp-servers.json")
    if not os.path.exists(src):
        return
    snap = json.load(open(src))
    data = json.load(open(claude_json)) if os.path.exists(claude_json) else {}
    live = data.setdefault("mcpServers", {})
    added, needs_key = [], []
    for name, cfg in snap.items():
        if name in live:
            continue
        cfg = json.loads(json.dumps(cfg))
        for key in ("headers", "env"):
            redacted = [k for k, v in cfg.get(key, {}).items() if v == REDACT]
            for k in redacted:
                del cfg[key][k]
                needs_key.append(f"{name} ({key}.{k})")
            if key in cfg and not cfg[key]:
                del cfg[key]
        live[name] = cfg
        added.append(name)
    if not added:
        print("mcpServers: all present (existing servers left untouched)")
        return
    print(f"mcpServers: {'would add' if dry else 'added'} {', '.join(added)}")
    if needs_key:
        print("  needs a key or sign-in: " + ", ".join(needs_key))
    if not dry:
        backup(claude_json)
        save_json(claude_json, data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--home", default=os.path.expanduser("~"))
    a = ap.parse_args()
    if not os.path.isdir(SNAP):
        sys.exit('Missing private Claude snapshot: ' + SNAP)
    os.umask(0o077)
    cl = os.path.join(a.home, ".claude")

    apply_json("settings.json", os.path.join(cl, "settings.json"), a.dry_run)
    apply_json("settings.local.json", os.path.join(cl, "settings.local.json"), a.dry_run)

    changed = 0
    for rel in ["CLAUDE.md", "statusline.sh"]:
        if os.path.exists(os.path.join(SNAP, rel)):
            changed += apply_file(rel, os.path.join(cl, rel), a.dry_run)
    for d in ["agents", "commands", "hooks"]:
        sd = os.path.join(SNAP, d)
        for name in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
            changed += apply_file(f"{d}/{name}", os.path.join(cl, d, name), a.dry_run)
    if not changed:
        print("files (CLAUDE.md, statusline, agents, commands, hooks): match")

    apply_mcp(os.path.join(a.home, ".claude.json"), a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
