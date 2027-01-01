import json
import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "roles" / "claude" / "files"
ANSI_PATTERN = re.compile(r"\x1b\[[0-9;]*m")

ScriptRunner = Callable[..., subprocess.CompletedProcess[str]]
SettingsWriter = Callable[[object], None]
SettingsReader = Callable[[], dict[str, object]]
VerbWriter = Callable[[str, str], None]
StatuslineRunner = Callable[[dict[str, object]], subprocess.CompletedProcess[str]]
RuleWriter = Callable[[str, str], Path]


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture
def fake_home(tmp_path: Path) -> Path:
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    return home


@pytest.fixture
def config_dir(fake_home: Path) -> Path:
    return fake_home / ".claude"


@pytest.fixture
def settings_path(config_dir: Path) -> Path:
    return config_dir / "settings.json"


@pytest.fixture
def write_settings(settings_path: Path) -> SettingsWriter:
    def _write(content: object) -> None:
        text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False, indent=2)
        settings_path.write_text(text, encoding="utf-8")

    return _write


@pytest.fixture
def read_settings(settings_path: Path) -> SettingsReader:
    def _read() -> dict[str, object]:
        return json.loads(settings_path.read_text(encoding="utf-8"))

    return _read


@pytest.fixture
def verbs_dir(config_dir: Path) -> Path:
    directory = config_dir / "spinner-verbs"
    directory.mkdir()
    return directory


@pytest.fixture
def write_verbs(verbs_dir: Path) -> VerbWriter:
    def _write(name: str, content: str) -> None:
        (verbs_dir / name).write_bytes(content.encode("utf-8"))

    return _write


@pytest.fixture
def run_script(fake_home: Path) -> ScriptRunner:
    def _run(
        name: str,
        stdin: str = "",
        env: dict[str, str] | None = None,
        path: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        environment = {"HOME": str(fake_home), "PATH": path if path is not None else os.environ["PATH"]}
        environment.update(env or {})
        return subprocess.run(
            ["/bin/bash", str(SCRIPTS_DIR / name)],
            input=stdin,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

    return _run


@pytest.fixture
def run_statusline(run_script: ScriptRunner) -> StatuslineRunner:
    def _run(payload: dict[str, object]) -> subprocess.CompletedProcess[str]:
        return run_script("statusline.sh", stdin=json.dumps(payload))

    return _run


@pytest.fixture
def statusline_payload(tmp_path: Path) -> dict[str, object]:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    return {
        "model": {"display_name": "Test Model"},
        "workspace": {"current_dir": str(workspace)},
        "context_window": {"context_window_size": 1000000, "used_percentage": 12.7},
    }


@pytest.fixture
def strip_ansi() -> Callable[[str], str]:
    def _strip(text: str) -> str:
        return ANSI_PATTERN.sub("", text)

    return _strip


@pytest.fixture
def rules_dir(config_dir: Path) -> Path:
    directory = config_dir / "rules" / "common"
    directory.mkdir(parents=True)
    return directory


@pytest.fixture
def write_rule(rules_dir: Path) -> RuleWriter:
    def _write(relative_path: str, content: str) -> Path:
        rule_path = rules_dir / relative_path
        rule_path.parent.mkdir(parents=True, exist_ok=True)
        rule_path.write_text(content, encoding="utf-8")
        return rule_path

    return _write
