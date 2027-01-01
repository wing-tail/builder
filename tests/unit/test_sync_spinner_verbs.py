import stat
from pathlib import Path

import pytest

from conftest import ScriptRunner, SettingsReader, SettingsWriter, VerbWriter

SCRIPT = "sync-spinner-verbs.sh"


class TestSyncSpinnerVerbs:
    def test_台詞が増えた_設定に反映される(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({"spinnerVerbs": {"mode": "replace", "verbs": ["one"]}})
        write_verbs("a.txt", "one\ntwo\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"]["verbs"] == ["one", "two"]

    def test_複数のファイル_ファイル名のバイト順で連結される(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "lower\n")
        write_verbs("B.txt", "upper\n")
        write_verbs("あ.txt", "kana\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"]["verbs"] == ["upper", "lower", "kana"]

    def test_空行と空白だけの行_取り込まれない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "one\n\n   \ntwo\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"]["verbs"] == ["one", "two"]

    def test_CRLFの改行_行末のCRが取り除かれる(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "one\r\ntwo\r\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"]["verbs"] == ["one", "two"]

    def test_spinnerVerbsのキーが無い_置き換えモードで作られる(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"] == {"mode": "replace", "verbs": ["one"]}

    def test_既存のモード_保持される(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({"spinnerVerbs": {"mode": "append", "verbs": []}})
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert read_settings()["spinnerVerbs"]["mode"] == "append"

    def test_他のキー_内容と並び順が保持される(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, read_settings: SettingsReader, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({"model": "m", "spinnerVerbs": {"mode": "replace", "verbs": []}, "env": {"KEY": "value"}})
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert list(read_settings().items()) == [
            ("model", "m"),
            ("spinnerVerbs", {"mode": "replace", "verbs": ["one"]}),
            ("env", {"KEY": "value"}),
        ]

    def test_設定ファイルの権限_保持される(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        settings_path.chmod(0o600)
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert stat.S_IMODE(settings_path.stat().st_mode) == 0o600

    def test_書き換えの後_一時ファイルが残らない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, config_dir: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert sorted(path.name for path in config_dir.iterdir()) == ["settings.json", "spinner-verbs"]

    def test_日本語の台詞_エスケープされずに書かれる(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "台詞／話者『作品』\n")

        # When
        run_script(SCRIPT)

        # Then
        assert "台詞／話者『作品』" in settings_path.read_text(encoding="utf-8")


class TestSyncSpinnerVerbsNoChange:
    def test_台詞が設定と同じ_設定ファイルが置き換えられない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({"spinnerVerbs": {"mode": "replace", "verbs": ["one", "two"]}})
        write_verbs("a.txt", "one\ntwo\n")
        inode_before = settings_path.stat().st_ino

        # When
        run_script(SCRIPT)

        # Then
        assert settings_path.stat().st_ino == inode_before

    @pytest.mark.parametrize(
        ("file_name", "content"),
        [
            pytest.param("a.txt", "\n  \n", id="台詞が0件"),
            pytest.param("a.md", "one\n", id="拡張子がtxtでない"),
        ],
    )
    def test_取り込む台詞が無い_設定が変わらない(
        self,
        run_script: ScriptRunner,
        write_settings: SettingsWriter,
        settings_path: Path,
        write_verbs: VerbWriter,
        file_name: str,
        content: str,
    ) -> None:
        # Given
        write_settings({"spinnerVerbs": {"mode": "replace", "verbs": ["keep"]}})
        before = settings_path.read_bytes()
        write_verbs(file_name, content)

        # When
        run_script(SCRIPT)

        # Then
        assert settings_path.read_bytes() == before

    def test_台詞のディレクトリが無い_設定が変わらない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path
    ) -> None:
        # Given
        write_settings({"spinnerVerbs": {"mode": "replace", "verbs": ["keep"]}})
        before = settings_path.read_bytes()

        # When
        run_script(SCRIPT)

        # Then
        assert settings_path.read_bytes() == before

    def test_設定ファイルが無い_作られない(
        self, run_script: ScriptRunner, settings_path: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert not settings_path.exists()

    def test_設定ファイルが壊れている_内容が変わらない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings("{ broken")
        write_verbs("a.txt", "one\n")

        # When
        run_script(SCRIPT)

        # Then
        assert settings_path.read_text(encoding="utf-8") == "{ broken"

    def test_jqが無い_設定が変わらない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, settings_path: Path, write_verbs: VerbWriter, tmp_path: Path
    ) -> None:
        # Given
        write_settings({})
        before = settings_path.read_bytes()
        write_verbs("a.txt", "one\n")
        empty_bin = tmp_path / "empty-bin"
        empty_bin.mkdir()

        # When
        run_script(SCRIPT, path=str(empty_bin))

        # Then
        assert settings_path.read_bytes() == before


class TestSyncSpinnerVerbsAsHook:
    def test_書き換えた場合_何も出力しない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings({})
        write_verbs("a.txt", "one\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert (result.stdout, result.stderr) == ("", "")

    def test_設定ファイルが壊れている_何も出力しない(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings("{ broken")
        write_verbs("a.txt", "one\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert (result.stdout, result.stderr) == ("", "")

    def test_設定ファイルが壊れている_正常終了する(
        self, run_script: ScriptRunner, write_settings: SettingsWriter, write_verbs: VerbWriter
    ) -> None:
        # Given
        write_settings("{ broken")
        write_verbs("a.txt", "one\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert result.returncode == 0

    def test_設定ディレクトリの環境変数_指定先の設定が書き換えられる(
        self, run_script: ScriptRunner, tmp_path: Path
    ) -> None:
        # Given
        other = tmp_path / "other-config"
        (other / "spinner-verbs").mkdir(parents=True)
        (other / "spinner-verbs" / "a.txt").write_text("one\n", encoding="utf-8")
        (other / "settings.json").write_text("{}", encoding="utf-8")

        # When
        run_script(SCRIPT, env={"CLAUDE_CONFIG_DIR": str(other)})

        # Then
        assert '"one"' in (other / "settings.json").read_text(encoding="utf-8")
