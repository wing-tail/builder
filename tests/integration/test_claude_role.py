from pathlib import Path

import pytest

from integration.conftest import EXISTING_HOOK, EXISTING_SETTINGS, AppliedHome

SYNC_COMMAND = "bash ~/.claude/hooks/sync-spinner-verbs.sh"
RELOAD_COMMAND = "bash ~/.claude/hooks/reload-rules.sh"
SYNC_HOOK = {"matcher": "startup", "hooks": [{"type": "command", "command": SYNC_COMMAND}]}
RELOAD_HOOK = {"matcher": "compact|clear", "hooks": [{"type": "command", "command": RELOAD_COMMAND}]}


class TestSettingsTag:
    @pytest.mark.parametrize(
        ("link", "target"),
        [
            pytest.param("statusline.sh", "statusline.sh", id="statusline"),
            pytest.param("hooks/sync-spinner-verbs.sh", "sync-spinner-verbs.sh", id="台詞の取り込みスクリプト"),
            pytest.param("spinner-verbs", "spinner-verbs", id="台詞の置き場所"),
        ],
    )
    def test_適用後_リポジトリへのsymlinkが配置される(
        self, settings_applied: AppliedHome, files_dir: Path, link: str, target: str
    ) -> None:
        # When
        resolved = (settings_applied.config_dir / link).readlink()

        # Then
        assert resolved == files_dir / target

    def test_適用後_statuslineが設定に登録される(self, settings_applied: AppliedHome) -> None:
        # When
        settings = settings_applied.settings()

        # Then
        assert settings["statusLine"] == {"type": "command", "command": "~/.claude/statusline.sh"}

    def test_適用後_既存のhookの後ろに取り込みのhookが登録される(self, settings_applied: AppliedHome) -> None:
        # When
        settings = settings_applied.settings()

        # Then
        assert settings["hooks"]["SessionStart"] == [EXISTING_HOOK, SYNC_HOOK]

    def test_適用後_管理対象でないキーが保持される(self, settings_applied: AppliedHome) -> None:
        # When
        settings = settings_applied.settings()

        # Then
        assert {key: settings[key] for key in ("model", "env")} | {"Stop": settings["hooks"]["Stop"]} == {
            "model": EXISTING_SETTINGS["model"],
            "env": EXISTING_SETTINGS["env"],
            "Stop": [EXISTING_HOOK],
        }

    def test_適用後_既存のキーの並び順が保持される(self, settings_applied: AppliedHome) -> None:
        # When
        settings = settings_applied.settings()

        # Then
        assert list(settings) == ["model", "hooks", "env", "statusLine"]

    def test_適用後_ルール関係が配置されない(self, settings_applied: AppliedHome) -> None:
        # When
        entries = sorted(path.name for path in settings_applied.config_dir.iterdir())

        # Then
        assert entries == ["hooks", "settings.json", "spinner-verbs", "statusline.sh"]

    def test_1回目の適用_変更が出る(self, settings_applied: AppliedHome) -> None:
        assert settings_applied.first_changed > 0

    def test_2回目の適用_変更が出ない(self, settings_applied: AppliedHome) -> None:
        assert settings_applied.second_changed == 0

    def test_登録された取り込みのhook_何も出力せず正常終了する(self, settings_applied: AppliedHome) -> None:
        # When
        result = settings_applied.run_hook(SYNC_COMMAND)

        # Then
        assert (result.returncode, result.stdout, result.stderr) == (0, "", "")

    def test_仮のホームへの適用_本来のホームに設定が作られない(
        self, settings_applied: AppliedHome, real_home: Path
    ) -> None:
        assert not (real_home / ".claude").exists()


class TestRulesTag:
    @pytest.mark.parametrize(
        ("link", "target"),
        [
            pytest.param("rules/common", "rules", id="共通ルール"),
            pytest.param("rule-references", "rule-references", id="参照ドキュメント"),
            pytest.param("hooks/reload-rules.sh", "reload-rules.sh", id="再注入スクリプト"),
        ],
    )
    def test_適用後_リポジトリへのsymlinkが配置される(
        self, rules_applied: AppliedHome, files_dir: Path, link: str, target: str
    ) -> None:
        # When
        resolved = (rules_applied.config_dir / link).readlink()

        # Then
        assert resolved == files_dir / target

    def test_設定ファイルが無い状態で適用_再注入のhookだけの設定が作られる(self, rules_applied: AppliedHome) -> None:
        # When
        settings = rules_applied.settings()

        # Then
        assert settings == {"hooks": {"SessionStart": [RELOAD_HOOK]}}

    def test_適用後_設定系が配置されない(self, rules_applied: AppliedHome) -> None:
        # When
        entries = sorted(path.name for path in rules_applied.config_dir.iterdir())

        # Then
        assert entries == ["hooks", "rule-references", "rules", "settings.json"]

    def test_2回目の適用_変更が出ない(self, rules_applied: AppliedHome) -> None:
        assert rules_applied.second_changed == 0

    def test_登録された再注入のhook_配置されたルールの一覧を出力する(self, rules_applied: AppliedHome) -> None:
        # When
        result = rules_applied.run_hook(RELOAD_COMMAND)

        # Then
        assert "- ~/.claude/rules/common/commit.md\n" in result.stdout

    def test_仮のホームへの適用_本来のホームに設定が作られない(self, rules_applied: AppliedHome, real_home: Path) -> None:
        assert not (real_home / ".claude").exists()


class TestBothTags:
    def test_適用後_hookが登録順に並ぶ(self, both_applied: AppliedHome) -> None:
        # When
        settings = both_applied.settings()

        # Then
        assert settings["hooks"]["SessionStart"] == [EXISTING_HOOK, SYNC_HOOK, RELOAD_HOOK]

    def test_片方ずつと両方を再適用_変更が出ない(self, both_applied: AppliedHome) -> None:
        assert both_applied.second_changed == 0
