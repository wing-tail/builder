---
paths: "**/*.go"
---

# Goテスト実装ガイド

本ドキュメントはGoにおけるテスト実装の具体的な手法を定義する。

---

## テストファイル構成

### ファイル名

- テストファイルは `_test.go` サフィックスを付ける
- 対象ファイルと同じディレクトリに配置

**例:**
```
pkg/example/
├── example.go
└── example_test.go
```

### パッケージ名

- テストパッケージは同一パッケージ名を使用（内部テスト）
- ブラックボックステストが必要な場合は `_test` サフィックス

**例:**
```go
// 内部テスト（プライベート関数にアクセス可能）
package example

// ブラックボックステスト（公開APIのみ）
package example_test
```

---

## Given-When-Thenパターン実装

### テーブル駆動テスト

Goでは複数ケースをテーブル駆動で実装する。

**例:**
```go
func TestParse(t *testing.T) {
    tests := []struct {
        name      string
        input     string
        expected  *Result
        wantError bool
    }{
        {
            name:     "正常なJSON: パース成功",
            input:    `{"key": "value"}`,
            expected: &Result{Key: "value"},
        },
        {
            name:      "不正なJSON: エラーを返す",
            input:     `{invalid}`,
            wantError: true,
        },
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            // Given
            parser := NewParser()

            // When
            result, err := parser.Parse(tt.input)

            // Then
            if tt.wantError {
                if err == nil {
                    t.Error("expected error, got nil")
                }
                return
            }
            if err != nil {
                t.Fatalf("unexpected error: %v", err)
            }
            if !reflect.DeepEqual(result, tt.expected) {
                t.Errorf("got %+v, want %+v", result, tt.expected)
            }
        })
    }
}
```

---

## モック実装

### HTTPサーバーモック

**例:**
```go
func TestHTTPClient(t *testing.T) {
    // Given
    mockServer := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        w.WriteHeader(http.StatusOK)
        w.Write([]byte(`{"status": "ok"}`))
    }))
    defer mockServer.Close()

    client := NewClient(mockServer.URL)

    // When
    result, err := client.Fetch()

    // Then
    if err != nil {
        t.Fatalf("unexpected error: %v", err)
    }
    if result.Status != "ok" {
        t.Errorf("got %s, want ok", result.Status)
    }
}
```

### ファイルシステムモック

インターフェースを使用してファイルシステムを抽象化する。

**例:**
```go
// 本番コード
type FileReader interface {
    Read(path string) ([]byte, error)
}

// テストコード
type MockFileReader struct {
    Content []byte
    Err     error
}

func (r *MockFileReader) Read(path string) ([]byte, error) {
    return r.Content, r.Err
}
```

---

## アサーション

標準ライブラリのみ使用する。

**例:**
```go
// 値の比較
if got != want {
    t.Errorf("got %v, want %v", got, want)
}

// 構造体の比較
if !reflect.DeepEqual(got, want) {
    t.Errorf("got %+v, want %+v", got, want)
}

// エラーの検証
if err == nil {
    t.Error("expected error, got nil")
}

// 致命的エラー（テスト続行不可）
if err != nil {
    t.Fatalf("unexpected error: %v", err)
}
```

---

## 禁止事項

- **`_test.go` サフィックスのないテストファイル**
- **テスト間での状態共有**（グローバル変数等）
- **実ファイルシステムの直接使用**
- **外部サービスへの実際の接続**
