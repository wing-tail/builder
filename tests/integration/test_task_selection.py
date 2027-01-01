import pytest

from integration.conftest import TaskLister

GUARD_TAG = "always"


def role_of(task_name: str) -> str:
    return task_name.split(" : ")[0] if " : " in task_name else ""


class TestTaskSelection:
    @pytest.mark.parametrize("tag", ["claude", "claude-rules"])
    def test_タグを指定_そのタグのclaudeロールのタスクだけが選ばれる(self, list_tasks: TaskLister, tag: str) -> None:
        # When
        tasks = [task for task in list_tasks("--tags", tag) if GUARD_TAG not in task.tags]

        # Then
        assert {(role_of(task.name), task.tags) for task in tasks} == {("claude", frozenset({tag}))}

    def test_2つのタグ_同じタスクに重ねて付いていない(self, list_tasks: TaskLister) -> None:
        # When
        tasks = list_tasks("--tags", "claude,claude-rules")

        # Then
        assert [task.name for task in tasks if {"claude", "claude-rules"} <= task.tags] == []

    def test_タグなし_両方のタグのタスクが含まれる(self, list_tasks: TaskLister) -> None:
        # When
        tags = set().union(*(task.tags for task in list_tasks()))

        # Then
        assert {"claude", "claude-rules"} <= tags

    def test_ルールのタグを除外_ルールのタスクが選ばれない(self, list_tasks: TaskLister) -> None:
        # When
        tasks = list_tasks("--skip-tags", "claude-rules")

        # Then
        assert [task.name for task in tasks if "claude-rules" in task.tags] == []

    def test_ルールのタグを除外_設定のタスクは選ばれる(self, list_tasks: TaskLister) -> None:
        # When
        tasks = list_tasks("--skip-tags", "claude-rules")

        # Then
        assert [task.name for task in tasks if "claude" in task.tags] != []

    def test_他のロールのタグを指定_claudeロールのタスクが選ばれない(self, list_tasks: TaskLister) -> None:
        # When
        tasks = list_tasks("--tags", "vim")

        # Then
        assert [task.name for task in tasks if role_of(task.name) == "claude"] == []
