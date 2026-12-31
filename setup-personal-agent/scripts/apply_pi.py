"""Restore portable Pi files. Pi itself installs the pinned packages on startup."""
import argparse, json, os, time
from pathlib import Path

src = Path(__file__).resolve().parents[1] / 'references/pi'
root = Path(os.environ.get('PI_CODING_AGENT_DIR') or '~/.pi/agent').expanduser()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--dry-run', action='store_true')
dry = parser.parse_args().dry_run


def merge(old, new):
    if isinstance(old, dict) and isinstance(new, dict):
        return {**old, **{k: merge(old.get(k), v) for k, v in new.items()}}
    if isinstance(old, list) and isinstance(new, list):
        return old + [v for v in new if v not in old]
    return new


def models(old, new):
    providers = old.setdefault('providers', {})
    for name, preset in new['providers'].items():
        known = name in providers
        live = providers.setdefault(name, {})
        for key, value in preset.items():
            if key != 'models' and not (known and key == 'apiKey'):
                live.setdefault(key, value)  # Never redirect existing credentials or sign-ins.
        if live.get('apiKey') == preset['apiKey']:
            print('Check provider auth:', name, preset['apiKey'])
        rows = live.setdefault('models', [])
        by_id = {m['id']: m for m in rows}
        for model in preset['models']:
            if model['id'] not in by_id:
                rows.append(model)
                continue
            row = by_id[model['id']]
            for key in ('promptCache', 'cost'):
                if key in model:
                    row[key] = model[key]
            if 'promptCacheKeyMode' in model.get('compat', {}):
                row.setdefault('compat', {}).update(model['compat'])
    return old


def package_id(pkg):
    source = pkg if isinstance(pkg, str) else pkg['source']
    return source.split('@')[0] if source.startswith('npm:pi-') else source


def settings(old, new):
    lazy, *pinned = new.pop('packages')
    replaced = {package_id(p) for p in pinned} | {'./dot-packages/pi-cc-compaction'}
    packages = [p for p in old.get('packages', []) if package_id(p) not in replaced]
    if not any(package_id(p) in ('./dot-packages/lazy', package_id(lazy)) for p in packages):
        packages.append(lazy)
    old['packages'] = packages + pinned
    return merge(old, new)


changes = []
for file in sorted(src.rglob('*')):
    if not file.is_file():
        continue
    target = root / file.relative_to(src)
    if target.is_symlink():
        raise SystemExit(f'Refusing symlink: {target}')
    before = target.read_bytes() if target.exists() else None
    after = file.read_bytes()
    if file.suffix == '.json':
        old = {} if before is None else json.loads(before)
        fn = {'settings.json': settings, 'models.json': models}.get(file.name, merge)
        preset = json.loads(after)
        if file.name == 'skill-lazy.json':
            private = Path.home() / '.config/setup-personal-agent/skill-lazy.json'
            if private.is_file():
                preset = merge(preset, json.loads(private.read_bytes()))
        data = fn(old, preset)
        if before is not None and data == json.loads(before):
            continue
        after = (json.dumps(data, indent=2) + '\n').encode()
    if before != after:
        changes.append((target, before, after))

os.umask(0o077)
for target, before, after in changes:
    print('Would restore' if dry else 'Restoring', target)
    if dry:
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    if (target.read_bytes() if target.exists() else None) != before:
        raise SystemExit(f'Concurrent edit: {target}')
    if before is not None:
        with target.with_name(f'{target.name}.bak-{time.time_ns()}').open('xb') as backup:
            backup.write(before)
    temp = target.with_name(f'.{target.name}.{os.getpid()}.tmp')
    with temp.open('xb') as out:
        out.write(after)
    temp.replace(target)
    if target.read_bytes() != after:
        raise SystemExit(f'Failed verification: {target}')
if not changes:
    print('Pi preset already matches:', root)
