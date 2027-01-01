import json
import os
import pwd
import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
PLAYBOOK = "ubuntu.yml"
CHANGED_PATTERN = re.compile(r"changed=(\d+)")
TASK_PATTERN = re.compile(r"^\s+(?P<name>.+)\tTAGS: \[(?P<tags>.*)\]$")

EXISTING_HOOK = {"hooks": [{"type": "command", "command": "existing.sh"}]}
EXISTING_SETTINGS = {
    "model": "existing-model",
    "hooks": {"SessionStart": [EXISTING_HOOK], "Stop": [EXISTING_HOOK]},
    "env": {"KEY": "value"},
}

PlaybookRunner = Callable[[Path, str], int]
TaskLister = Callable[..., list["ListedTask"]]


@dataclass(frozen=True)
class ListedTask:
    name: str
    tags: frozenset[str]


@dataclass(frozen=True)
class AppliedHome:
    home: Path
    first_changed: int
    second_changed: int

    @property
    def config_dir(self) -> Path:
        return self.home / ".claude"

    def settings(self) -> dict[str, object]:
        return json.loads((self.config_dir / "settings.json").read_text(encoding="utf-8"))

    def run_hook(self, command: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["/bin/bash", "-c", command],
            env={"HOME": str(self.home), "PATH": os.environ["PATH"]},
            capture_output=True,
            text=True,
            check=False,
        )


def ansible_environment(home: Path) -> dict[str, str]:
    return {
        "HOME": str(home),
        "PATH": os.environ["PATH"],
        "ANSIBLE_NOCOLOR": "1",
        "PYTHONWARNINGS": "ignore",
    }


@pytest.fixture(scope="session")
def files_dir() -> Path:
    return REPO_ROOT / "roles" / "claude" / "files"


@pytest.fixture(scope="session")
def real_home() -> Path:
    return Path(pwd.getpwuid(os.getuid()).pw_dir)


@pytest.fixture(scope="session")
def run_playbook() -> PlaybookRunner:
    def _run(home: Path, tags: str) -> int:
        result = subprocess.run(
            ["ansible-playbook", PLAYBOOK, "--tags", tags],
            cwd=REPO_ROOT,
            env=ansible_environment(home),
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        return int(CHANGED_PATTERN.search(result.stdout).group(1))

    return _run


@pytest.fixture(scope="session")
def list_tasks(tmp_path_factory: pytest.TempPathFactory) -> TaskLister:
    home = tmp_path_factory.mktemp("list-tasks-home")

    def _list(*options: str) -> list[ListedTask]:
        result = subprocess.run(
            ["ansible-playbook", PLAYBOOK, "--list-tasks", *options],
            cwd=REPO_ROOT,
            env=ansible_environment(home),
            capture_output=True,
            text=True,
            check=True,
        )
        matches = (TASK_PATTERN.match(line) for line in result.stdout.splitlines())
        return [
            ListedTask(name=match["name"], tags=frozenset(tag.strip() for tag in match["tags"].split(",")))
            for match in matches
            if match and not match["name"].startswith("play #")
        ]

    return _list


@pytest.fixture(scope="class")
def home_with_settings(tmp_path_factory: pytest.TempPathFactory) -> Path:
    home = tmp_path_factory.mktemp("home-with-settings")
    (home / ".claude").mkdir()
    (home / ".claude" / "settings.json").write_text(json.dumps(EXISTING_SETTINGS, indent=2) + "\n", encoding="utf-8")
    return home


@pytest.fixture(scope="class")
def empty_home(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return tmp_path_factory.mktemp("empty-home")


@pytest.fixture(scope="class")
def settings_applied(home_with_settings: Path, run_playbook: PlaybookRunner) -> AppliedHome:
    first = run_playbook(home_with_settings, "claude")
    second = run_playbook(home_with_settings, "claude")
    return AppliedHome(home=home_with_settings, first_changed=first, second_changed=second)


@pytest.fixture(scope="class")
def rules_applied(empty_home: Path, run_playbook: PlaybookRunner) -> AppliedHome:
    first = run_playbook(empty_home, "claude-rules")
    second = run_playbook(empty_home, "claude-rules")
    return AppliedHome(home=empty_home, first_changed=first, second_changed=second)


@pytest.fixture(scope="class")
def both_applied(home_with_settings: Path, run_playbook: PlaybookRunner) -> AppliedHome:
    first = run_playbook(home_with_settings, "claude,claude-rules")
    run_playbook(home_with_settings, "claude")
    second = run_playbook(home_with_settings, "claude-rules") + run_playbook(home_with_settings, "claude,claude-rules")
    return AppliedHome(home=home_with_settings, first_changed=first, second_changed=second)
