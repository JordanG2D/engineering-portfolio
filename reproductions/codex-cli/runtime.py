"""Compare Code Mode results across host states using pinned, disposable releases."""
import csv
import hashlib
import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


def event(kind, **fields):
    obj = dict(type=kind, **fields)
    return f"event: {kind}\ndata: {json.dumps(obj)}\n\n"


def run(binary, optional):
    observations = []

    class Mock(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def do_POST(self):
            if self.path != '/v1/responses' or len(observations) >= 2:
                self.send_error(400)
                return
            size = int(self.headers.get('content-length', '0'))
            if not 0 < size <= 4_194_304:
                self.send_error(413)
                return
            data = self.rfile.read(size)
            if self.headers.get('content-encoding') == 'zstd':
                data = subprocess.check_output(['zstd', '-dc'], input=data)
            req = json.loads(data)
            tools = [r.get('name', r['type']) for r in req.get('tools', [])]
            outputs = [r['output'] for r in req.get('input', [])
                       if r.get('type') == 'custom_tool_call_output' and r.get('call_id') == 'call_1']
            observations.append(dict(tools=tools, outputs=outputs))
            n = len(observations)
            if n == 1 and 'exec' in tools:
                item = dict(type='custom_tool_call', id='ctc_1', call_id='call_1',
                            name='exec', input="text('G2D_' + (6 * 7))", status='completed')
            else:
                item = dict(type='message', id='msg_1', role='assistant', status='completed',
                            content=[dict(type='output_text', text='Done', annotations=[])])
            rid = f'resp_{n}'
            events = [
                event('response.created', response=dict(id=rid, status='in_progress')),
                event('response.output_item.done', output_index=0, item=item),
                event('response.completed', response=dict(id=rid, status='completed', output=[item])),
            ]
            data = ''.join(events).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    with tempfile.TemporaryDirectory() as temp, http.server.HTTPServer(('127.0.0.1', 0), Mock) as server:
        root = Path(temp)
        home, work, tmp = root / 'home', root / 'empty', root / 'tmp'
        for d in (home, work, tmp):
            d.mkdir()
        env = dict(PATH='/usr/bin:/bin', HOME=str(home), CODEX_HOME=str(home),
                   TMPDIR=str(tmp), LANG='C.UTF-8')
        last = root / 'last.txt'
        args = [str(binary.resolve()), 'exec', '-o', str(last), '--ephemeral',
                '--skip-git-repo-check', '--ignore-user-config', '--json', '-s', 'read-only',
                '-m', 'gpt-5.1-codex', '--enable', 'code_mode_host',
                '--enable', 'code_mode' if optional else 'code_mode_only']
        for setting in [
            'web_search="disabled"', 'project_doc_max_bytes=0', 'model_provider="fixture"',
            'model_providers.fixture.name="fixture"',
            f'model_providers.fixture.base_url="http://127.0.0.1:{server.server_port}/v1"',
            'model_providers.fixture.wire_api="responses"',
            'model_providers.fixture.request_max_retries=0',
            'model_providers.fixture.stream_max_retries=0',
            'analytics.enabled=false', 'check_for_update_on_startup=false',
            'features.enable_request_compression=false', 'features.shell_snapshot=false',
        ]:
            args.extend(['-c', setting])
        args.append('Run one synthetic arithmetic check.')
        thread = threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            p = subprocess.run(args, cwd=work, env=env, stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=45)
            # Replace only the throwaway home path here. Thread ID is handled in the comparison.
            return dict(exit=p.returncode, last=last.read_text() if last.is_file() else None,
                        requests=observations, stderr=p.stderr,
                        events=[json.loads(line.replace(str(home), '<HOME>'))
                                for line in p.stdout.splitlines()])
        finally:
            server.shutdown()
            thread.join(3)


packages = {
    'dcc97abc0a36f577c9705f9906e3fdfb041561389dacf1e1ed18e3f09f0128a1': '0.180.0',
    'a4a5255a407df601e92bedc87bb3a3610f7afe5991b6798c301643304488f87a': '0.164.0-alpha.11.1',
}
if not __debug__ or os.geteuid() == 0 or len(sys.argv) < 2:
    sys.exit('Run unprivileged, without -O, with one or both verified archives')


def inspect(root, version, name):
    optional = name.startswith('optional')
    result = run(root / 'bin/codex', optional)
    events = result['events']
    requests = result['requests']
    assert result['exit'] == 0 and result['last'] == 'Done', result['stderr'][:750]
    assert events[-1]['type'] == 'turn.completed' and not any(e['type'] == 'turn.failed' for e in events)
    assert events[0]['type'] == 'thread.started' and events[0]['thread_id']
    del events[0]['thread_id']
    serialized = json.dumps(events, sort_keys=True)
    assert requests and not requests[0]['outputs']
    tools = requests[0]['tools']
    if 'exec' in tools:
        assert len(requests) == 2 and len(requests[1]['outputs']) == 1
        value = requests[1]['outputs'][0]
        if isinstance(value, list) and any(t.get('text') == 'G2D_42' for t in value):
            outcome = 'computed'
        elif 'Permission denied' in str(value):
            outcome = 'denied'
        elif 'host executable was not found' in str(value) or 'No such file or directory' in str(value):
            outcome = 'missing'
        else:
            raise AssertionError(str(value)[:260])
    else:
        assert optional and 'exec_command' in tools and len(requests) == 1
        outcome = 'direct-tools-offered'
    messages = [e['item']['message'] for e in events if e.get('item', {}).get('type') == 'error'
                and 'Code Mode is unavailable' in e['item']['message']]
    if name.startswith(('intact', 'restored')):
        assert outcome == 'computed'
    if name.startswith('denied') or name == 'optional-denied':
        assert outcome == 'denied' and 'Permission denied' in result['stderr'] and not messages
    if name in ('missing', 'directory'):
        assert 'fail closed' in serialized
        assert outcome == 'missing' or (name == 'directory' and outcome == 'denied')
    if name == 'optional-missing':
        assert outcome == 'direct-tools-offered' and 'Falling back to direct tools' in serialized
    # The missing-host controls can include a random extraction path in their warning.
    digest = hashlib.sha256(serialized.replace(str(root), '<PKG>').encode()).hexdigest()
    writer.writerow([version, name, outcome, 'yes' if messages else 'no', result['exit'],
                     result['last'], events[-1]['type'], len(events), digest])
    return serialized


writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow('release,case,observed_tool_result,host_warning,exit,last_message,last_event,event_count,normalized_events_sha256'.split(','))
for path in sys.argv[1:]:
    with tempfile.TemporaryDirectory() as d, open(path, 'rb') as archive:
        root = Path(d)
        digest = hashlib.file_digest(archive, 'sha256').hexdigest()
        if digest not in packages:
            sys.exit('Unexpected release digest')
        archive.seek(0)
        subprocess.run(['tar', '--zstd', '--no-same-owner', '-xf', '-'], cwd=root,
                       stdin=archive, env={'PATH': '/usr/bin:/bin'}, check=True)
        version = packages[digest]
        assert json.loads((root / 'codex-package.json').read_text())['version'] == version
        host = root / 'bin/codex-code-mode-host'
        assert host.is_file() and not host.is_symlink()
        original = host.stat().st_mode & 0o777
        assert original == 0o755, 'Expected the host in this disposable extraction to have mode 0755'
        for i in range(1, 4):
            success = inspect(root, version, 'intact-' + str(i))
            host.chmod(0o644)
            failure = inspect(root, version, 'denied-' + str(i))
            host.chmod(original)
            assert success == failure, 'CLI JSON differs, inspect the events'
        saved = host.rename(root / 'parked')
        inspect(root, version, 'missing')
        inspect(root, version, 'optional-missing')
        host.mkdir(mode=0o700)
        inspect(root, version, 'directory')
        host.rmdir()
        saved.rename(host)
        host.chmod(0o644)
        inspect(root, version, 'optional-denied')
        host.chmod(original)
        inspect(root, version, 'restored')
