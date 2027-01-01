import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from conftest import StatuslineRunner

GREEN = "\x1b[32m"
YELLOW = "\x1b[33m"
RED = "\x1b[31m"
DATETIME_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}")
RESET_EPOCH = 1767225600
RESET_TIME_IN_JAPAN = "2026-01-01 09:00:00"


class TestStatuslineFirstLine:
    def test_モデル名_表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert " | Test Model | " in strip_ansi(result.stdout)

    def test_作業ディレクトリ_末尾の名前だけが表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert " | workspace | " in strip_ansi(result.stdout)

    def test_現在時刻_日時の形式で先頭に表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert DATETIME_PATTERN.fullmatch(strip_ansi(result.stdout)[:19])

    def test_トークン数_3桁ごとにカンマで区切られる(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert "(120,000 / 1,000,000)" in strip_ansi(result.stdout)

    def test_小数の使用率_小数点以下が切り捨てられる(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert "] 12% " in strip_ansi(result.stdout)

    def test_使用率が無い_0パーセントと表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        statusline_payload["context_window"] = {}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert "[░░░░░░░░░░] 0% (0 / 0)" in strip_ansi(result.stdout)

    def test_使用率50パーセント_ゲージの半分が埋まる(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        statusline_payload["context_window"] = {"context_window_size": 200000, "used_percentage": 50}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert "[█████░░░░░] 50%" in strip_ansi(result.stdout)

    @pytest.mark.parametrize(
        ("percentage", "color"),
        [
            pytest.param(49, GREEN, id="50未満は緑"),
            pytest.param(50, YELLOW, id="50以上は黄"),
            pytest.param(69, YELLOW, id="70未満は黄"),
            pytest.param(70, RED, id="70以上は赤"),
        ],
    )
    def test_使用率の境界_色が切り替わる(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], percentage: int, color: str
    ) -> None:
        # Given
        statusline_payload["context_window"] = {"context_window_size": 200000, "used_percentage": percentage}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert f"{color}[" in result.stdout

    def test_正常な入力_正常終了する(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert result.returncode == 0


class TestStatuslineBranch:
    def test_gitリポジトリの外_ブランチが表示されない(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert " | Test Model | workspace | " in strip_ansi(result.stdout)

    def test_gitリポジトリの中_ブランチ名が表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        workspace = Path(str(statusline_payload["workspace"]["current_dir"]))
        subprocess.run(["git", "init", "--quiet", "--initial-branch", "feat/sample", str(workspace)], check=True)

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert " | Test Model | feat/sample | workspace | " in strip_ansi(result.stdout)

    def test_worktreeの情報がある_worktreeと元のブランチが表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        statusline_payload["worktree"] = {"name": "wt1", "branch": "feat/a", "original_branch": "main"}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert " | wt:wt1(feat/a←main) | " in strip_ansi(result.stdout)


class TestStatuslineRateLimits:
    def test_利用上限の情報が無い_1行だけ出力される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object]
    ) -> None:
        # When
        result = run_statusline(statusline_payload)

        # Then
        assert len(result.stdout.splitlines()) == 1

    def test_5時間と7日の上限_2行目に並んで表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        statusline_payload["rate_limits"] = {
            "five_hour": {"used_percentage": 20.4},
            "seven_day": {"used_percentage": 71},
        }

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert strip_ansi(result.stdout).splitlines()[1] == "5h limit [██░░░░░░░░] 20% | 7d limit [███████░░░] 71%"

    @pytest.mark.parametrize(
        "resets_at",
        [
            pytest.param(RESET_EPOCH, id="整数のエポック秒"),
            pytest.param(RESET_EPOCH + 0.75, id="小数のエポック秒"),
        ],
    )
    def test_リセット時刻_日本時間で表示される(
        self,
        run_statusline: StatuslineRunner,
        statusline_payload: dict[str, object],
        strip_ansi: Callable[[str], str],
        resets_at: float,
    ) -> None:
        # Given
        statusline_payload["rate_limits"] = {"five_hour": {"used_percentage": 10, "resets_at": resets_at}}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert strip_ansi(result.stdout).splitlines()[1].endswith(f"10% / {RESET_TIME_IN_JAPAN}")

    def test_7日の上限だけがある_区切りなしで表示される(
        self, run_statusline: StatuslineRunner, statusline_payload: dict[str, object], strip_ansi: Callable[[str], str]
    ) -> None:
        # Given
        statusline_payload["rate_limits"] = {"seven_day": {"used_percentage": 5}}

        # When
        result = run_statusline(statusline_payload)

        # Then
        assert strip_ansi(result.stdout).splitlines()[1] == "7d limit [░░░░░░░░░░] 5%"
