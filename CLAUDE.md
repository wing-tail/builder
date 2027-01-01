# CLAUDE - builder

builder プロジェクトの Claude Code 開発ガイド

## プロジェクト概要

- **プロジェクト名**: builder
- **目的**: ローカル開発端末（macOS、Ubuntu / WSL2）を Ansible で自動セットアップする
- **メインブランチ**: main

## プロジェクト構成

```
builder/
├── .claude/
│   └── rules/                    # プロジェクト固有のルール（自動読み込み）
├── docs/
│   ├── development.md            # 開発ルール
│   └── initiatives/              # 施策管理
├── inventory/                    # Ansible インベントリ
├── roles/                        # セットアップのブロック（タグ単位）
├── tests/                        # 静的検査と自動テスト（コンテナ上で実行）
├── vars/                         # OS 別のパッケージ定義
├── mac.yml / ubuntu.yml          # OS 別の入口
├── workstation.yml               # 両 OS 共通の内部処理
├── CLAUDE.md                     # このファイル
└── README.md                     # 利用手順
```

---

## プロジェクト固有の必須読み込み

**開発作業を行う場合、以下のファイルを読み込むこと:**

- `docs/development.md` - プロジェクト固有の開発ルール
- `README.md` - 利用手順とブロック（タグ）の構成

---

## 進行中施策

- claude-code-setup: `docs/initiatives/claude-code-setup/`
