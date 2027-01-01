from pathlib import Path

from conftest import RuleWriter, ScriptRunner

SCRIPT = "reload-rules.sh"
HOOK_OUTPUT_LIMIT = 10000
CONDITIONAL_RULE = "---\npaths:\n  - \"**/*.py\"\n---\n\n# 条件付きルール\n"


def listed_rules(output: str) -> list[str]:
    section = output.split("--- 共通ルール ---\n")[1].split("\n\n")[0]
    return [line.removeprefix("- ") for line in section.splitlines()]


class TestReloadRulesList:
    def test_常時読み込みのルール_ホームを基準にした表記で一覧に出る(
        self, run_script: ScriptRunner, write_rule: RuleWriter
    ) -> None:
        # Given
        write_rule("commit.md", "# コミット\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == ["~/.claude/rules/common/commit.md"]

    def test_複数のルール_サブディレクトリを含めてパス順に並ぶ(
        self, run_script: ScriptRunner, write_rule: RuleWriter
    ) -> None:
        # Given
        write_rule("testing/naming.md", "# 命名\n")
        write_rule("security.md", "# セキュリティ\n")
        write_rule("commit.md", "# コミット\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == [
            "~/.claude/rules/common/commit.md",
            "~/.claude/rules/common/security.md",
            "~/.claude/rules/common/testing/naming.md",
        ]

    def test_条件付きのルール_一覧に出ない(self, run_script: ScriptRunner, write_rule: RuleWriter) -> None:
        # Given
        write_rule("commit.md", "# コミット\n")
        write_rule("coding-standard/python.md", CONDITIONAL_RULE)

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == ["~/.claude/rules/common/commit.md"]

    def test_本文の区切り線の間にpathsの記述がある_一覧に出る(
        self, run_script: ScriptRunner, write_rule: RuleWriter
    ) -> None:
        # Given
        write_rule("layout.md", "# 配置\n\n---\n\npaths: の書き方\n\n---\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == ["~/.claude/rules/common/layout.md"]

    def test_md以外のファイル_一覧に出ない(self, run_script: ScriptRunner, write_rule: RuleWriter) -> None:
        # Given
        write_rule("commit.md", "# コミット\n")
        write_rule("notes.txt", "memo\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == ["~/.claude/rules/common/commit.md"]

    def test_ルールのディレクトリがsymlink_リンク先のルールが一覧に出る(
        self, run_script: ScriptRunner, config_dir: Path, tmp_path: Path
    ) -> None:
        # Given
        source = tmp_path / "source-rules"
        source.mkdir()
        (source / "commit.md").write_text("# コミット\n", encoding="utf-8")
        (config_dir / "rules").mkdir()
        (config_dir / "rules" / "common").symlink_to(source)

        # When
        result = run_script(SCRIPT)

        # Then
        assert listed_rules(result.stdout) == ["~/.claude/rules/common/commit.md"]


class TestReloadRulesInstruction:
    def test_出力の先頭_再読み込みが必須である旨の見出し(
        self, run_script: ScriptRunner, write_rule: RuleWriter
    ) -> None:
        # Given
        write_rule("commit.md", "# コミット\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert result.stdout.splitlines()[0] == "=== ルールの再読み込み（必須） ==="

    def test_プロジェクトの節_施策の参照ドキュメントの位置を示す(
        self, run_script: ScriptRunner, write_rule: RuleWriter
    ) -> None:
        # Given
        write_rule("commit.md", "# コミット\n")

        # When
        result = run_script(SCRIPT)

        # Then
        assert result.stdout.split("--- プロジェクト ---\n")[1].splitlines() == [
            "- プロジェクトのルートにある CLAUDE.md（存在する場合）",
            "- CLAUDE.md の「進行中施策」に施策がある場合:",
            "  - ~/.claude/rule-references/initiative-guide.md",
            "  - ~/.claude/rule-references/initiative-workflow.md",
            "  - 施策ディレクトリの context.md、overview.md、decisions.md",
        ]

    def test_ルールのディレクトリが無い_何も出力しない(self, run_script: ScriptRunner) -> None:
        # When
        result = run_script(SCRIPT)

        # Then
        assert (result.stdout, result.stderr, result.returncode) == ("", "", 0)


class TestReloadRulesWithRepositoryRules:
    def test_リポジトリのルール一式_出力がhookの上限に収まる(
        self, run_script: ScriptRunner, config_dir: Path, repo_root: Path
    ) -> None:
        # Given
        (config_dir / "rules").mkdir()
        (config_dir / "rules" / "common").symlink_to(repo_root / "roles" / "claude" / "files" / "rules")

        # When
        result = run_script(SCRIPT)

        # Then
        assert 0 < len(result.stdout) < HOOK_OUTPUT_LIMIT

    def test_リポジトリのルール一式_言語別の規約が一覧に出ない(
        self, run_script: ScriptRunner, config_dir: Path, repo_root: Path
    ) -> None:
        # Given
        (config_dir / "rules").mkdir()
        (config_dir / "rules" / "common").symlink_to(repo_root / "roles" / "claude" / "files" / "rules")

        # When
        result = run_script(SCRIPT)

        # Then
        assert [rule for rule in listed_rules(result.stdout) if Path(rule).stem in {"go", "python", "typescript"}] == []
