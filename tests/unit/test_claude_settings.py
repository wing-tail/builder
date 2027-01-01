import copy

from claude_settings import FilterModule, merge_claude_settings

STARTUP_HOOK = {"matcher": "startup", "hooks": [{"type": "command", "command": "startup.sh"}]}
RELOAD_HOOK = {"matcher": "compact|clear", "hooks": [{"type": "command", "command": "reload.sh"}]}
OTHER_HOOK = {"hooks": [{"type": "command", "command": "other.sh"}]}


class TestMergeClaudeSettings:
    def test_辞書同士_再帰的にマージされる(self) -> None:
        # Given
        current = {"statusLine": {"type": "command", "command": "old.sh", "padding": 1}}
        fragment = {"statusLine": {"command": "new.sh"}}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert result == {"statusLine": {"type": "command", "command": "new.sh", "padding": 1}}

    def test_リストに無い要素_末尾に追加される(self) -> None:
        # Given
        current = {"hooks": {"SessionStart": [OTHER_HOOK]}}
        fragment = {"hooks": {"SessionStart": [STARTUP_HOOK]}}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert result["hooks"]["SessionStart"] == [OTHER_HOOK, STARTUP_HOOK]

    def test_リストに同じ要素がある_並び順が変わらない(self) -> None:
        # Given
        current = {"hooks": {"SessionStart": [STARTUP_HOOK, OTHER_HOOK]}}
        fragment = {"hooks": {"SessionStart": [STARTUP_HOOK]}}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert result["hooks"]["SessionStart"] == [STARTUP_HOOK, OTHER_HOOK]

    def test_辞書でもリストでもない値_置き換えられる(self) -> None:
        # Given
        current = {"model": "old"}
        fragment = {"model": "new"}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert result == {"model": "new"}

    def test_現在の設定に無いキー_既存のキーの後ろに追加される(self) -> None:
        # Given
        current = {"env": {"KEY": "value"}}
        fragment = {"statusLine": {"type": "command"}}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert list(result.items()) == [("env", {"KEY": "value"}), ("statusLine", {"type": "command"})]

    def test_空の設定_管理キーだけの設定になる(self) -> None:
        # Given
        current: dict[str, object] = {}
        fragment = {"hooks": {"SessionStart": [STARTUP_HOOK]}}

        # When
        result = merge_claude_settings(current, fragment)

        # Then
        assert result == fragment

    def test_2つの管理キーを繰り返し適用_並び順が変わらない(self) -> None:
        # Given
        first = {"hooks": {"SessionStart": [STARTUP_HOOK]}}
        second = {"hooks": {"SessionStart": [RELOAD_HOOK]}}
        once = merge_claude_settings(merge_claude_settings({}, first), second)

        # When
        twice = merge_claude_settings(merge_claude_settings(once, first), second)

        # Then
        assert twice == once

    def test_入力の設定_書き換えられない(self) -> None:
        # Given
        current = {"hooks": {"SessionStart": [OTHER_HOOK]}}
        original = copy.deepcopy(current)
        fragment = {"hooks": {"SessionStart": [STARTUP_HOOK]}}

        # When
        merge_claude_settings(current, fragment)

        # Then
        assert current == original

    def test_結果の変更_管理キーに波及しない(self) -> None:
        # Given
        fragment = {"statusLine": {"type": "command"}}
        result = merge_claude_settings({}, fragment)

        # When
        result["statusLine"]["type"] = "changed"

        # Then
        assert fragment == {"statusLine": {"type": "command"}}


class TestFilterModule:
    def test_フィルタの一覧_マージ関数を公開する(self) -> None:
        # Given
        module = FilterModule()

        # When
        filters = module.filters()

        # Then
        assert filters == {"merge_claude_settings": merge_claude_settings}
