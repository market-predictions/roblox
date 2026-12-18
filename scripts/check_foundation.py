from pathlib import Path
import json

required = ['README.md', 'AGENTS.md', 'docs/ARCHITECTURE.md', 'docs/DEVELOPMENT_FLOW.md', 'docs/ENGINEERING_GUIDELINES.md', 'docs/ADR.md', 'docs/ROADMAP.md', 'assets/README.md', 'tests/README.md', 'src/server/init.server.luau', 'src/client/init.client.luau', 'src/shared/Version.luau']
for name in required:
    assert Path(name).is_file() and Path(name).stat().st_size, name
project = json.loads(Path('default.project.json').read_text())
assert project['tree']['$className'] == 'DataModel'
def check(node):
    if isinstance(node, dict):
        if '$path' in node:
            assert Path(node['$path']).exists(), node['$path']
        for value in node.values():
            check(value)
check(project['tree'])
print('Foundation structure and mapping passed; no Rojo build or runtime test performed.')
