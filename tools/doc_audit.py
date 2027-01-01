"""Offline advisory check of explicitly scoped documents. No remote requests."""
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote


def prose(text):
    text = re.sub(r'(?ms)^ {0,3}(\x60{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$', '', text)
    return re.sub(r'\x60[^\x60\n]*\x60', '', text)


def anchors(text):
    ids = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)', text, re.I))
    for title in re.findall(r'^#{1,6}\s+(.+)$', text, re.M):
        title = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', title)
        slug = re.sub(r'[^\w -]', '', title.strip().lower()).replace(' ', '-')
        key, n = slug, 0
        while key in ids:
            n += 1
            key = f'{slug}-{n}'
        ids.add(key)
    return ids


def subscription(source, observer, triggers):
    # The pilot uses a top-level name and a single flow list of workflow names.
    name = re.search(r'^name:\s*([^\n]+)', source, re.M)
    watch = re.search(r'^\s+workflows:\s*\[([^]]*)\]', observer, re.M)
    return bool(name and watch and
                name[1].strip(' "\'') in [s.strip(' "\'') for s in watch[1].split(',')] and
                re.search(r'types:\s*\[completed\]', observer) and
                all(re.search(r'^  '+re.escape(t)+':', source, re.M) for t in triggers))


def audit(root, config, changed, snapshot=None):
    """Return category and source path only. A snapshot supplies Git paths and selected text."""
    root = root.resolve()
    found = set()

    def local(key):
        path = (root / key).resolve()
        return path.relative_to(root).as_posix() if path.is_relative_to(root) else None

    def present(key):
        key = local(key)
        if key is None:
            return False
        if snapshot is not None:
            return key in snapshot or any(k.startswith(key + '/') for k in snapshot)
        return (root / key).exists()

    def read(key):
        key = local(key)
        if key is None or not key.endswith(('.md', '.yaml', '.yml')):
            return ''
        if snapshot is not None:
            return snapshot.get(key) or ''
        path = root / key
        if not path.is_file():
            return ''
        return path.read_text(encoding='utf-8')

    for doc in config.get('required', []):
        if not read(doc).strip():
            found.add(('required', doc))
    for doc in config.get('docs', []):
        body = prose(read(doc))
        for href in re.findall(r'\]\(([^)\s]+)(?:\s+"[^"]*")?\)', body):
            if href.startswith(('https://', 'http://', 'mailto:', 'tel:')):
                continue
            path, _, fragment = unquote(href).partition('#')
            target = Path(doc).parent / path.split('?')[0] if path else Path(doc)
            if path.startswith(('/', 'file:')) or not present(str(target)):
                found.add(('link', doc))
            elif fragment and not path and fragment not in anchors(body):
                found.add(('anchor', doc))
    if 'source' in config:
        src, obs = read(config['source']), read(config['observer'])
        if config.get('examples'):
            blocks = re.findall(r'\x60{3}yaml\n(.*?)\n\x60{3}', src, re.S)
            src = next((b for b in blocks if 'project-event-intake.yml@' in b), '')
            obs = next((b for b in blocks if 'workflow_run:' in b), '')
        if not subscription(src, obs, config.get('triggers', [])):
            found.add(('workflow', config['source']))
    for pair in config.get('pairs', []):
        touched = changed.intersection(pair)
        if len(touched) == 1:
            found.add(('translation', next(iter(touched))))
    for watch in config.get('evidence', []):
        if any(path.startswith(tuple(watch['inputs'])) for path in changed):
            if watch['report'] not in changed:
                found.add(('review', watch['report']))
    for key, until in config.get('exceptions', {}).items():
        if datetime.date.fromisoformat(until) < datetime.date.today():
            found.add(('expired', key))
        else:
            found.discard(('required', key))
    return found


def git(*args):
    return subprocess.check_output(['git', *args]).decode('utf-8')


def main():
    root = Path.cwd()
    cfg = json.loads(Path('.doc-audit.json').read_text(encoding='utf-8'))
    changed, before = set(), set()
    comparing = os.environ.get('GITHUB_EVENT_NAME') == 'pull_request'
    if comparing:
        # pull_request checks out a merge commit. Its first parent is the base revision.
        changed = set(git('diff', '--name-only', '-z', 'HEAD^1', 'HEAD').split('\0')) - {''}
        snap = dict.fromkeys(git('ls-tree', '-rz', '--name-only', 'HEAD^1').split('\0'))
        keys = set(cfg['required'] + cfg['docs']) | {cfg.get('source'), cfg.get('observer')}
        for key in keys:
            if key in snap and key and key.endswith(('.md', '.yml', '.yaml')):
                snap[key] = git('show', 'HEAD^1:' + key)
        before = audit(root, cfg, set(), snap)
    after = audit(root, cfg, changed)
    for code, source in sorted(after):
        label = ('existing' if (code, source) in before else 'new') if comparing else 'snapshot'
        safe = re.sub(r'[^a-zA-Z0-9_./-]', '_', source)
        print(f'::warning::{label} {code} in {safe}')
    print(f'documentation advisory | findings={len(after)} | resolved={len(before-after)} | compared={comparing}')
    print('Remote links and access require separate review. No approval is implied.')


if __name__ == '__main__':
    main()
