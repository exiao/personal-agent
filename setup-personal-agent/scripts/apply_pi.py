"""Restore portable Pi files. Pi installs the pinned npm packages on startup; this installs the patched one."""
import argparse, hashlib, json, os, shutil, subprocess, tempfile, time
from pathlib import Path

src = Path(__file__).resolve().parents[1] / 'references/pi'
root = Path(os.environ.get('PI_CODING_AGENT_DIR') or '~/.pi/agent').expanduser()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--dry-run', action='store_true')
dry = parser.parse_args().dry_run

# Codex compaction for OpenCodex models: a pinned release plus our patch, so it can read the prompt cache.
CODEX_COMPACT = '@narumitw/pi-codex-compact@0.57.5'
CODEX_INTEGRITY = 'sha512-/zEmDdiAJEqVhXhMBspvVGB+0KrkUOM6aGtys9AgYQKo0j8yyBVjXpp7l2/5biBouGwVxeI8PXxZwYykAjFRjw=='
TUI_KIT = '@narumitw/pi-tui-kit@0.81.1'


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
            for key in ('promptCache', 'cost', 'api'):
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


def install_codex_compact():
    patch = src.parent / 'codex-compact.patch'
    target = root / 'dot-packages/codex-compact'
    stamp = f'{CODEX_COMPACT} {hashlib.sha256(patch.read_bytes()).hexdigest()}\n'
    marker = target / '.preset'
    if marker.is_file() and marker.read_text() == stamp:
        return False
    print('Would install' if dry else 'Installing', CODEX_COMPACT, 'with patch in', target)
    if dry:
        return True
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as work:
        def run(*cmd, cwd=work):
            return subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.PIPE, text=True).stdout
        pack, = json.loads(run('npm', 'pack', '--json', '--ignore-scripts', CODEX_COMPACT))
        if pack['integrity'] != CODEX_INTEGRITY:
            raise SystemExit(f'Unexpected contents: {CODEX_COMPACT}')
        run('tar', 'xzf', pack['filename'])
        package = Path(work) / 'package'
        run('patch', '-p1', '-i', str(patch), cwd=package)
        run('npm', 'install', '--ignore-scripts', '--omit=dev', '--legacy-peer-deps', '--no-audit', '--no-fund', TUI_KIT, cwd=package)
        (package / '.preset').write_text(stamp)
        if target.exists():
            target.rename(target.with_name(f'{target.name}.bak-{time.time_ns()}'))
        shutil.move(str(package), str(target))
    return True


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
installed = install_codex_compact()  # Before the settings that depend on it.
staged, done = [], []
try:
    for target, before, after in changes:
        print('Would restore' if dry else 'Restoring', target)
        if dry:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = target.with_name(f'.{target.name}.{os.getpid()}.tmp')
        with temp.open('xb') as out:
            staged.append((temp, target, before, after))
            out.write(after)
        if before is not None:
            with target.with_name(f'{target.name}.bak-{time.time_ns()}').open('xb') as backup:
                backup.write(before)
    for temp, target, before, after in staged:
        if (target.read_bytes() if target.exists() else None) != before:
            raise SystemExit(f'Concurrent edit: {target}')
        temp.replace(target)
        done.append((target, before, after))
        if target.read_bytes() != after:
            raise SystemExit(f'Failed verification: {target}')
except BaseException:
    # Settings, models and extensions depend on each other: put back every file replaced so far.
    for target, before, after in reversed(done):
        try:
            if target.read_bytes() != after:
                print('Left alone, changed by someone else:', target)
            elif before is None:
                target.unlink()
            else:
                target.write_bytes(before)
        except OSError as error:  # Keep restoring the rest.
            print('Could not put back:', target, error)
    raise
finally:
    for temp, *_ in staged:
        temp.unlink(missing_ok=True)
if not changes and not installed:
    print('Pi preset already matches:', root)
