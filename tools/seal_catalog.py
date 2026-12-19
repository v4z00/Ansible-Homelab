"""Refresh staged description references from the add-on and Allgm Git trees."""

import json
from pathlib import Path
import re
import sys

FENCE = re.compile(r'^```json\n(.*?)\n```', re.M | re.S)


def main():
    base = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(base / 'update_check'))
    from staging_manifest import addon_allowed, digest_objects, git, repo_tree

    root = Path.cwd()
    tree = repo_tree(root, ':index', addon_allowed)
    allgm = repo_tree(base, 'HEAD')
    descriptor = json.loads(git(root, 'show', ':controller-addon.json'))
    mount, exports = descriptor['mount_prefix'], descriptor['exports']
    targets = {f'{mount}/{name}': name for name in tree if name.startswith(('playbooks/', 'roles/'))}
    for path in tree:
        if not path.startswith('descriptions/') or not path.endswith('.md'):
            continue
        document = git(root, 'show', ':' + path).decode()
        match = FENCE.search(document)
        if not match:
            continue
        data = json.loads(match[1])
        hashes = {}
        for ref in data['sources']:
            source = targets.get(ref, ref)
            if source in tree:
                installed = ref
                if path in exports:
                    installed = exports.get(source, f'{mount}/{source}' if f'{mount}/{source}' in targets else source)
                hashes[installed] = digest_objects(root, {source: tree[source]})[source]['sha256']
            elif ref in allgm:
                hashes[ref] = digest_objects(base, {ref: allgm[ref]})[ref]['sha256']
            else:
                raise ValueError(f'{path}: unknown catalog source {ref}')
        data['sources'] = list(hashes)
        data['source_hashes'] = hashes
        block = json.dumps(data, ensure_ascii=False, indent=2)
        if match[1] == block:
            continue
        target = root / path
        if target.read_text() != document:
            raise ValueError(f'Stage or stash unstaged changes to {path} before sealing the catalog.')
        target.write_text(document[: match.start(1)] + block + document[match.end(1) :])
        git(root, 'add', '--', path)


if __name__ == '__main__':
    main()
