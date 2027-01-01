---
paths: "**/*.go"
---

# Goコーディング規約

## フォーマット

- `gofmt` / `goimports` によるフォーマットを遵守
- `golint` / `staticcheck` の警告を解消

---

## エラーハンドリング

- エラーは必ずハンドリングする（`_` で無視しない）
- エラーメッセージは具体的で有用な情報を含める

```go
// Good
if err != nil {
    return fmt.Errorf("failed to open file %s: %w", path, err)
}

// Bad
result, _ := doSomething()  // エラー無視
```

---

## 命名規則

### パッケージ名

- 小文字のみ
- 短く簡潔に
- 単数形

```go
// Good
package client
package config

// Bad
package httpClient  // 大文字
package utilities   // 複数形
```

### 変数・関数名

- キャメルケース
- エクスポートする場合は先頭大文字

```go
// Good
var maxRetries int
func NewClient() *Client

// Bad
var max_retries int  // スネークケース
```

### 定数

- キャメルケース（Goの慣習に従う）

```go
// Good
const defaultTimeout = 30 * time.Second
const MaxConnections = 100

// Bad
const DEFAULT_TIMEOUT = 30  // スネークケース
```

### インターフェース

- 動詞+er の形式

```go
// Good
type Reader interface { Read(p []byte) (n int, err error) }
type Writer interface { Write(p []byte) (n int, err error) }
type Closer interface { Close() error }

// Bad
type FileOperations interface { ... }
```

---

## 禁止事項

- **エラーの無視**（`_` での破棄）
- **フォーマット未適用のコード**
- **リンター警告の放置**
