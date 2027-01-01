---
paths:
  - "**/*.py"
---

# Python テスト規約

## フレームワーク

**pytest を使用する**

---

## ファイル構造

```
project/
├── src/
│   └── lib/
│       └── module.py
└── tests/
    ├── conftest.py          # 共通フィクスチャ
    ├── lib/
    │   ├── conftest.py      # lib用フィクスチャ
    │   └── test_module.py
    └── commands/
        ├── conftest.py      # commands用フィクスチャ
        └── test_command.py
```

### 命名規則

- テストファイル: `test_{module_name}.py`
- テストクラス: `Test{機能名}`
- テストメソッド: `test_{条件}_{期待動作}` または日本語

---

## フィクスチャ管理

### 原則

- **フィクスチャは `conftest.py` に集約する**
- テストファイル内でのフィクスチャ定義は禁止
- 階層ごとに `conftest.py` を配置し、スコープを管理

### conftest.py の配置

| 場所 | 用途 |
|------|------|
| `tests/conftest.py` | 全テスト共通のフィクスチャ |
| `tests/lib/conftest.py` | lib テスト用フィクスチャ |
| `tests/commands/conftest.py` | commands テスト用フィクスチャ |

### フィクスチャ例（conftest.py）

```python
import pytest
import pandas as pd

@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        'itemId': ['i1', 'i2'],
        'result': ['OK', 'NG'],
    })

@pytest.fixture
def mock_api_response():
    return {'status': 'success', 'data': []}
```

---

## テストクラス構造

```python
class TestCalculateMetrics:
    def test_正常なデータ_正しい指標を返す(self, sample_dataframe):
        # Given
        df = sample_dataframe

        # When
        result = calculate_metrics(df)

        # Then
        assert result['accuracy'] == 0.85

    def test_空のデータ_ゼロを返す(self):
        # Given
        data = []

        # When
        result = calculate_metrics(data)

        # Then
        assert result['accuracy'] == 0
```

---

## モック

### 基本パターン

```python
from unittest.mock import mock_open, patch

class TestFileProcessor:
    def test_ファイル読み込み_成功(self):
        # Given
        mock_content = "test content"

        # When
        with patch("builtins.open", mock_open(read_data=mock_content)):
            result = read_file("test.txt")

        # Then
        assert result == mock_content
```

### pandas DataFrame のモック

```python
def test_CSV読み込み_DataFrameを返す(self):
    # Given
    mock_df = pd.DataFrame({'col1': [1, 2], 'col2': ['a', 'b']})

    # When
    with patch("pandas.read_csv", return_value=mock_df):
        result = load_csv("test.csv")

    # Then
    assert len(result) == 2
```

---

## パラメータ化テスト

```python
import pytest

class TestValidation:
    @pytest.mark.parametrize("input_value,expected", [
        ("OK", True),
        ("NG", True),
        ("INVALID", False),
        ("", False),
    ])
    def test_値の検証(self, input_value, expected):
        # When
        result = validate(input_value)

        # Then
        assert result == expected
```

---

## 禁止事項

- **テストファイル内でのフィクスチャ定義**（conftest.py に集約）
- **実ファイルシステムへのアクセス**（モックを使用）
- **実APIの呼び出し**（モックを使用）
- **テスト間での状態共有**
