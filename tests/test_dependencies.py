from pathlib import Path
import re


def test_optimizer_dependency_declared_for_both_install_paths():
    root = Path(__file__).resolve().parents[1]
    assert any(line.startswith("scipy>=") for line in
               (root / "requirements.txt").read_text().splitlines())
    project = (root / "pyproject.toml").read_text()
    assert re.search(r'dependencies\s*=\s*\[[^\]]*"scipy>=', project)
