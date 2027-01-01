---
paths:
  - "**/*.py"
---

# Python コーディング規約

## 命名規則

| 対象 | 規則 | 例 |
|------|------|-----|
| ファイル・ディレクトリ | snake_case | `order_processor.py`, `report_builder/` |
| クラス | PascalCase | `OrderProcessor`, `ApiClient` |
| 定数 | UPPER_SNAKE_CASE | `DEFAULT_TIMEOUT`, `MAX_RETRIES` |
| 変数・関数 | snake_case | `process_order`, `retry_counts` |
| プライベート | _先頭アンダースコア | `_internal_method`, `_helper` |

---

## 型ヒント

### 原則

- **すべての関数に型ヒントを付与する**
- 戻り値の型も必ず指定する
- `Any` 型の使用は原則禁止

### 基本パターン

```python
def process_data(items: List[str], count: int) -> Dict[str, Any]:
    pass

def load_file(path: str) -> Optional[pd.DataFrame]:
    pass
```

### 許容される例外

- ラムダ式
- 単純なリスト内包表記

---

## エラーハンドリング

### 原則

- **具体的な例外をキャッチする**（`except Exception` は避ける）
- すべてのエラーをロガーで記録
- 例外の再送出時は `raise` のみを使用

### 基本パターン

```python
try:
    result = operation()
except ValueError as e:
    logger.error(f"Invalid value: {e}")
    raise
except IOError as e:
    logger.error(f"IO error: {e}")
    return None
```

### 禁止パターン

```python
# NG: 広すぎる例外キャッチ
except Exception:
    pass

# NG: 例外の握りつぶし
except:
    pass
```

---

## ロギング規約

### 原則

- **print文の使用は原則禁止**
- `logging` モジュールまたはプロジェクト指定のロガーを使用
- 構造化データとしてコンテキストを記録

### ログレベル

- **debug**: 開発時のデバッグ情報
- **info**: 通常の操作フロー
- **warning**: 異常だが処理継続可能
- **error**: エラー発生

---

## インポート順序

1. 標準ライブラリ
2. サードパーティライブラリ
3. ローカルモジュール

各グループは空行で区切る。

```python
import logging
import sys
from pathlib import Path

import pandas as pd
from typing import Dict, List, Optional

from src.lib.metrics import calculate_metrics
```

---

## Docstring

### 原則

- **公開関数にはdocstringを書かない**（コードを自己説明的に）
- 複雑なアルゴリズムや非直感的な実装のみ「なぜ」を説明

### 許容されるケース

- 公開APIの仕様説明が必要な場合
- 複雑な引数の制約がある場合

---

## 禁止事項

- **`Any` 型の乱用**
- **`except Exception` / `except:` での広すぎるキャッチ**
- **print文の使用**（ロガーを使用）
- **型ヒントなしの関数定義**
