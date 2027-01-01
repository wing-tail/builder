---
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript コーディング規約

## 命名規則

| 対象 | 規則 | 例 |
|------|------|-----|
| ファイル・ディレクトリ | camelCase | `orderProcessor.ts`, `reportBuilder/` |
| 型定義 | PascalCase | `RequestBody`, `ApiResult`, `Order` |
| 定数 | UPPER_SNAKE_CASE | `DEFAULT_TIMEOUT`, `RATE_LIMITS` |
| 変数・関数 | camelCase | `handleOrderProcessing`, `retryCounts` |
| クラス | PascalCase | `OrderProcessor`, `CacheManager` |

---

## 型安全性

### 原則

- **`any` 型の使用は原則禁止**
- 型推論を活用し、明示的な型指定は必要最小限に

### 代替手法

- `unknown` + 型ガード
- ジェネリクス
- ユニオン型

---

## エラーハンドリング

### 原則

- **`catch (error: unknown)` を必ず使用**
- 型ガードでエラーの型を安全に絞り込む
- すべてのエラーをロガーで記録

### 基本パターン

```typescript
try {
  await operation();
} catch (error: unknown) {
  if (error instanceof Error) {
    logger.error('Operation failed', error);
  }
  throw error;
}
```

### 例外: try-finally構文

エラーのキャッチを目的としない `try-finally` 構文（リソースのクリーンアップ等）では、`catch` 節は不要。

```typescript
// OK: クリーンアップ目的のtry-finally
try {
  await operation();
} finally {
  cleanup();
}
```

---

## ロギング規約

### 原則

- **console.log/error/warn等の直接使用禁止**
- プロジェクト指定のロガーを使用すること
- 構造化データとしてコンテキストを記録

### ログレベル

- **info**: 通常の操作フロー
- **warn**: 異常だが処理継続可能
- **error**: エラー発生

---

## インポート順序

1. 外部ライブラリ
2. 内部モジュール（パスエイリアス使用）

---

## 禁止事項

- **`any` 型の使用**
- **`catch (error)` での型指定なし**
- **console直接使用**
- **相対パスでのimport**（パスエイリアスを使用）
