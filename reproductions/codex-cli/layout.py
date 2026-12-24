"""Compare only the Unix reuse predicate with the release builder. No installation."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

TARGET = 'x86_64-unknown-linux-musl'
PINS = {
    '0.180.0': (
        'dcc97abc0a36f577c9705f9906e3fdfb041561389dacf1e1ed18e3f09f0128a1',
        'a1b306ce2341477eb7d1394055936020e2e1e2889ef02381b2265b57b37b991d',
        '36f5ab92eecc1b8aa4d21373f8012386e1297731b6505ee581d081b0370f47da',
        '162ce9d801af3ec441dcfa8e65eb2b4f3675a4d6660a18e40a19810fc1ff124b'),
    '0.164.0-alpha.11.1': (
        'a4a5255a407df601e92bedc87bb3a3610f7afe5991b6798c301643304488f87a',
        '95d14ccaba915e52a3f0cc590638ca5ac510086ff6a23dc9ac9f77e957403a93',
        'aa0b4f6652b27b512ffe759c9e2609909e90ea076716625b5a941e52f38ff2ed',
        'dc015638b251e81cfb60f2b63dc905a65b6f145da13e4b46baf601983e029066'),
}


def sources(folder, tag, stage, num):
    package = 'pkg' + str(num)
    module = stage / package
    module.mkdir()
    (module / '__init__.py').touch()
    scripts = ['install/install.sh', 'codex_package/targets.py', 'codex_package/layout.py']
    for filename, digest in zip(scripts, PINS[tag][1:], strict=True):
        src = (Path(folder) / filename).read_bytes()
        if hashlib.sha256(src).hexdigest() != digest:
            sys.exit('Source mismatch ' + filename)
        if filename.endswith('.py'):
            (module / Path(filename).name).write_bytes(src)
        else:
            install = src.decode()
    chunks = []
    for name in ('version_from_binary', 'release_dir_is_complete'):
        block, = re.findall(rf'^{name}\(\) \{{.*?^\}}$', install, re.S | re.M)
        chunks.append(block)
    sh = '\n'.join(chunks + ['release_dir_is_complete "$1" "$2" "$3" package'])
    return importlib.import_module(package + '.layout'), importlib.import_module(package + '.targets'), sh


def check(version, archive, modules, stable, root):
    layout, targets, _ = modules
    tree = root / f'{version}-{TARGET}'
    tree.mkdir()
    with open(archive, 'rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != PINS[version][0]:
            sys.exit('Wrong archive for ' + version)
        stream.seek(0)
        subprocess.run(['tar', '--zstd', '--no-same-owner', '-xf', '-'], cwd=tree,
                       stdin=stream, env={'PATH': '/usr/bin:/bin'}, check=True)
    (tree / 'codex').symlink_to('bin/codex')
    fixed, count = re.subn(r'\[ -x ("\$release_dir/[^"]+") \]', r'[ -f \1 ] && [ -x \1 ]', stable)
    assert count == 8
    env = dict(PATH='/usr/bin:/bin', HOME=str(root), TMPDIR=str(root / 'tmp'))

    def predicate(text):
        p = subprocess.run(['/bin/sh', '-c', text, 'probe', tree, version, TARGET],
                           cwd=root, env=env, capture_output=True, timeout=12)
        assert p.returncode in (0, 1) and not p.stderr and not p.stdout, p
        return p.returncode == 0

    def compare(name, path='', good=True):
        try:
            layout.validate_package_dir(tree, targets.PACKAGE_VARIANTS['codex'], targets.TARGET_SPECS[TARGET])
            valid = True
        except RuntimeError as exc:
            if good or path not in str(exc):
                raise
            valid = False
        original, changed = predicate(stable), predicate(fixed)
        print(','.join([version, name, path] + ['accept' if x else 'reject'
                                              for x in (valid, original, changed)]), flush=True)
        assert valid == changed == good
        assert original == (good or name == 'directory')

    compare('intact')
    paths = ['bin/codex-code-mode-host', 'codex-path/rg', 'codex-resources/bwrap']
    if json.loads((tree / 'codex-package.json').read_text()).get('execServer'):
        paths.append('bin/codex-exec-server')
    for path in paths:
        item = tree / path
        assert item.is_file() and not item.is_symlink()
        mode = item.stat().st_mode & 0o777
        parked = item.rename(root / 'stored')
        compare('missing', path, False)
        item.mkdir(mode=0o700)
        compare('directory', path, False)
        item.rmdir()
        item.symlink_to(parked)
        compare('file-link', path)
        item.unlink()
        parked.rename(item)
        item.chmod(0o644)
        compare('not-executable', path, False)
        item.chmod(mode)
    compare('restored')


if not __debug__ or os.geteuid() == 0 or len(sys.argv) not in (3, 5):
    sys.exit('Run unprivileged without -O: layout.py stable/scripts stable.tar.zst [alpha/scripts alpha.tar.zst]')
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    (root / 'tmp').mkdir()
    os.environ['CODEX_REPO_ROOT'] = temp
    sys.path.insert(0, temp)
    print('release,condition,helper,builder,stable_installer,regular_and_executable')
    for i, (folder, archive) in enumerate(zip(sys.argv[1::2], sys.argv[2::2], strict=True)):
        version = list(PINS)[i]
        mods = sources(folder, version, root, i)
        if i == 0:
            installer = mods[2]
        check(version, archive, mods, installer, root)
