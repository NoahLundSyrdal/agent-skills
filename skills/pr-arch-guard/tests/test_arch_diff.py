import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "arch_diff.py"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def commit(repo, files):
    for name, content in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if content is None:
            path.unlink()
        else:
            path.write_text(content)
        git(repo, "add", "--", name)
    git(repo, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test")
    return git(repo, "rev-parse", "HEAD")


def scan(repo, base, *options):
    result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo),
                             "--base", base, *options], capture_output=True, text=True)
    return result.returncode, json.loads(result.stdout)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    return tmp_path


def test_python_new_cycle_forbidden_layer_and_transitive_impact(repo):
    base = commit(repo, {
        "src/pkg/__init__.py": "",
        "src/pkg/consumer.py": "from . import ui\n",
        "src/pkg/ui.py": "print('initial')\n",
        "src/pkg/db.py": "from . import ui\n",
    })
    commit(repo, {"src/pkg/ui.py": "# new import\nfrom .db import value\n"})
    status, report = scan(repo, base, "--forbid", "*ui.py:*db.py")
    assert status == 1
    assert report["added_edges"] == [{"source": "src/pkg/ui.py", "target": "src/pkg/db.py", "line": 2}]
    assert report["cycles"][0]["path"] == ["src/pkg/ui.py", "src/pkg/db.py", "src/pkg/ui.py"]
    assert report["boundary_violations"][0]["rule"] == "*ui.py:*db.py"
    assert "src/pkg/consumer.py" in report["impact"]["src/pkg/ui.py"]["head_importers"]


def test_typescript_reexport_and_emitted_extension_cycle(repo):
    base = commit(repo, {
        "ui/index.ts": "export {\n  view\n} from '../view.js'\n",
        "view.tsx": "export function view() {}\n",
    })
    commit(repo, {"view.tsx": "// import '../not-real'\nimport './ui';\nexport function view() {}\n"})
    status, report = scan(repo, base)
    assert status == 1
    assert report["cycles"][0]["path"] == ["view.tsx", "ui/index.ts", "view.tsx"]
    assert report["added_edges"][0]["line"] == 2


def test_rust_sibling_and_external_module(repo):
    base = commit(repo, {
        "crate/src/lib.rs": "mod api;\nmod store;\n",
        "crate/src/api.rs": "pub struct View;\n",
        "crate/src/store/mod.rs": "use crate::api::View;\n",
    })
    commit(repo, {"crate/src/api.rs": "use super::store::Persist;\npub struct View;\n"})
    status, report = scan(repo, base, "--forbid", "*api.rs:*/store/*")
    assert status == 1
    assert report["cycles"][0]["path"] == [
        "crate/src/api.rs", "crate/src/store/mod.rs", "crate/src/api.rs"
    ]
    assert report["impact"]["crate/src/api.rs"]["head_importers"] == [
        "crate/src/lib.rs", "crate/src/store/mod.rs"
    ]


def test_existing_cycle_and_removed_edges_are_not_regressions(repo):
    base = commit(repo, {"a.py": "import b\n", "b.py": "import a\n", "c.py": "import a\n"})
    commit(repo, {"a.py": "import b\nVALUE = 1\n", "c.py": None})
    status, report = scan(repo, base, "--forbid", "a.py:b.py")
    assert status == 0
    assert not report["cycles"] and not report["boundary_violations"]
    assert report["removed_edges"] == [{"source": "c.py", "target": "a.py", "line": 1}]
    assert report["impact"]["a.py"] == {"base_importers": ["b.py", "c.py"], "head_importers": ["b.py"]}


def test_enlarged_existing_cycle_is_regression(repo):
    base = commit(repo, {"a.py": "import b\n", "b.py": "import a\n", "c.py": "import a\n"})
    commit(repo, {"b.py": "import a\nimport c\n"})
    status, report = scan(repo, base)
    assert status == 1
    assert report["cycles"][0]["path"] == ["b.py", "c.py", "a.py", "b.py"]
