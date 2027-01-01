---
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript テスト規約

## フレームワーク

プロジェクトで採用されているテストフレームワークに従う。

新規プロジェクトでこれから導入する場合は **Vitest** を推奨する。

---

## ファイル構造

```
src/
├── lib/
│   ├── module.ts
│   └── module.test.ts      # 同一ディレクトリに配置
└── __tests__/              # または専用ディレクトリ
    └── module.test.ts
```

### 命名規則

- テストファイル: `{module}.test.ts` または `{module}.spec.ts`
- テストスイート: `describe('{機能名}', ...)`
- テストケース: `it('条件: 期待動作', ...)` または日本語

---

## Given-When-Thenパターン

```typescript
describe('Calculator', () => {
  it('正の数同士の加算: 正しい和を返す', () => {
    // Given
    const calculator = new Calculator();
    const a = 2;
    const b = 3;

    // When
    const result = calculator.add(a, b);

    // Then
    expect(result).toBe(5);
  });
});
```

---

## モック

### 基本パターン

```typescript
import { mock, MockProxy } from 'jest-mock-extended';

describe('UserService', () => {
  let mockRepository: MockProxy<UserRepository>;
  let service: UserService;

  beforeEach(() => {
    // Given
    mockRepository = mock<UserRepository>();
    service = new UserService(mockRepository);
  });

  it('ユーザーID指定: ユーザー情報を返す', async () => {
    // Given
    const expectedUser = { id: '1', name: 'Test' };
    mockRepository.findById.mockResolvedValue(expectedUser);

    // When
    const result = await service.getUser('1');

    // Then
    expect(result).toEqual(expectedUser);
    expect(mockRepository.findById).toHaveBeenCalledWith('1');
  });
});
```

### HTTPモック

```typescript
import nock from 'nock';

it('APIエラー(500): エラーをスローする', async () => {
  // Given
  nock('https://api.example.com')
    .get('/users/1')
    .reply(500);

  // When
  const result = client.getUser('1');

  // Then
  await expect(result).rejects.toThrow();
});
```

---

## 非同期テスト

```typescript
it('非同期処理: 結果を返す', async () => {
  // Given
  const service = new AsyncService();

  // When
  const result = await service.fetchData();

  // Then
  expect(result).toBeDefined();
});

it('タイムアウト: エラーをスローする', async () => {
  // Given
  const service = new SlowService();

  // When
  const result = service.slowOperation();

  // Then
  await expect(result).rejects.toThrow('Timeout');
});
```

---

## カバレッジ

全ての指標で100%を達成すること:
- Statements
- Branches
- Functions
- Lines

---

## 禁止事項

- **実APIへの接続**（モックを使用）
- **テスト間での状態共有**
- **`any` 型の使用**（テストコードでも禁止）
- **非同期テストでの `done` コールバック使用**（async/awaitを使用）
