# builder

ローカル開発端末用の Ansible 設定です。macOS と Ubuntu（WSL2 を含む）のどちらを構築するか、コマンドで指定します。
いくつかのブロックに分かれており、通常は全ブロックを一括実行します。個別実行には --tags を使います。

## 初回準備

Ubuntu では先に Homebrew の前提パッケージを入れます。

```sh
sudo apt-get update
sudo apt-get install -y build-essential procps curl file git
```

両 OS 共通で、Homebrew が未導入なら [公式手順](https://brew.sh/) で導入し、
インストール後に表示される brew shellenv の設定をシェルに反映します。
既存環境ではそのまま次へ進めます。

```sh
brew install git ansible
git clone https://github.com/wing-tail/builder.git
cd builder
ansible-galaxy collection install -r requirements.yml
```

## OS を指定して実行

リポジトリ直下で使用する OS のコマンドを **1つだけ** 実行します。
`ansible.cfg` が [inventory/hosts.yml](inventory/hosts.yml) を読み込みます。
ローカルタスクには Ansible 本体と同じ Python を使います。実機と指定した OS が異なる場合は変更前に停止します。
workstation.yml は両 OS が共有する内部処理です。

**初回実行前に**、次のファイルはバックアップなしで置き換えられるため、必要なら退避してください。

- `~/.vimrc`
- `~/.claude/statusline.sh`

### macOS

```sh
ansible-playbook mac.yml
```

### Ubuntu / WSL2

```sh
ansible-playbook ubuntu.yml
```

実行するタスクの一覧だけを確認する場合は、末尾に `--list-tasks` を付けます。

## ツールとアプリ

- [共通設定](vars/common.yml) に両 OS で使う brew_common と casks_common を定義します。
- [Mac 設定](vars/mac.yml) と [Ubuntu 設定](vars/ubuntu.yml) に各 OS の brew_taps、brew_packages、casks を定義します。
- 選んだ OS のパッケージと Cask を共通リストに追加して適用します。

`tools` または `apps` の実行時は最初に Homebrew の情報を更新します。
選択した一覧の Formula と Cask は `state: latest` で未導入ならインストールし、更新対象ならアップグレードします。
管理外のパッケージを一括更新する処理はありません。

| 対象 | 内容 |
|---|---|
| 共通 | Git、gh、Vim、Deno、AWS CLI、Go、Rust、uv、fnm、jq、ansible-lint、shellcheck など |
| Mac | Docker CLI、Compose、Colima、Lima guest agents、zsh-completions |
| Ubuntu | HashiCorp tap、Terraform、Docker Engine、Docker CLI、Compose、Buildx |
| 共通の apps | `claude-code@latest`、`codex` |
| Mac の apps | cmux、Chrome、VS Code、Tailscale など |

```sh
# macOS 個別
ansible-playbook mac.yml --tags tools
ansible-playbook mac.yml --tags apps
ansible-playbook mac.yml --tags vim
ansible-playbook mac.yml --tags claude
ansible-playbook mac.yml --tags claude-rules
ansible-playbook mac.yml --tags zsh

# Ubuntu / WSL2 個別
ansible-playbook ubuntu.yml --tags tools
ansible-playbook ubuntu.yml --tags docker
ansible-playbook ubuntu.yml --tags apps
ansible-playbook ubuntu.yml --tags vim
ansible-playbook ubuntu.yml --tags claude
ansible-playbook ubuntu.yml --tags claude-rules
```

特定のブロックを除いて実行する場合は、`--skip-tags` を使います。

```sh
ansible-playbook mac.yml --skip-tags claude-rules
```

### 管理者認証

管理者権限が必要なブロックを処理する場合は、現在のユーザーの sudo パスワードの入力が求められます。
対話端末から実行してください。対象がすべて導入済みでも入力を求めます。空入力の場合は処理前に停止します。
`-K` は不要です。パスワードは Ansible のログへ出さずにモジュールへ渡します。
モジュールは実行時に権限 0700 の一時スクリプトを作成し、処理終了時に削除します。
個別アプリの GUI 承認やシステム設定の許可は別途必要になる場合があります。

## Claude Code の設定

Claude Code のユーザー設定（`~/.claude`）を、2つのブロックでセットアップします。

| タグ | 内容 |
|---|---|
| `claude` | ステータスライン、スピナーの台詞の取り込み |
| `claude-rules` | 全プロジェクト共通のルール、その参照ドキュメント、ルールの再読み込み |

### 配置の方法

- スクリプトとルールは、このリポジトリ内のファイルを指す symlink として `~/.claude` に配置します。
  `git pull` で更新すると、そのまま反映されます。
- リポジトリを移動または削除すると symlink が切れます。移動した場合は、もう一度実行してください。
- `~/.claude/settings.json` は置き換えません。builder が管理するキー（`statusLine` と、`hooks.SessionStart` の該当要素）だけを追加し、他の設定は保持します。

### スピナーの台詞

スピナーに表示する台詞は、テキストファイルで持ち込みます。

- 置き場所: [roles/claude/files/spinner-verbs/](roles/claude/files/spinner-verbs/)
- 形式: 拡張子 `.txt`、UTF-8、1行に1つの台詞。空行は無視されます。ファイルはいくつに分けても構いません。
- このディレクトリのファイルは Git で追跡されません。

台詞は Claude Code の起動時に `settings.json` の `spinnerVerbs` へ取り込まれ、次回の起動から表示に反映されます。
セットアップの後にファイルを置いたり書き換えたりしても、playbook の再実行は不要です。
台詞のファイルが1つも無い場合は、`spinnerVerbs` に触れません。ファイルがある場合、`spinnerVerbs` の台詞はファイルの内容で置き換えられます。

### 共通ルール

`claude-rules` は、[roles/claude/files/rules/](roles/claude/files/rules/) のルールを `~/.claude/rules/common/` に配置します。
配置したルールは、すべてのプロジェクトで Claude Code に読み込まれます。
コンテキストの圧縮（compact）やクリア（clear）の後には、ルールを読み直すよう Claude Code に指示します。

同等のルールをプロジェクト側で管理している環境では、二重に読み込まれないよう、このブロックを除いて実行してください。

```sh
ansible-playbook mac.yml --skip-tags claude-rules
```

### 取り外し

1. `~/.claude` にある、このリポジトリを指す symlink を削除します。
2. `~/.claude/settings.json` から、`statusLine` と、`hooks.SessionStart` のうち `~/.claude/hooks/` 配下のスクリプトを呼ぶ要素を削除します。

## テスト

静的検査（構文チェック、ansible-lint、shellcheck）と自動テストを、コンテナ上でまとめて実行します。Docker が必要です。

```sh
docker compose run --rm --build test
```

自動テストは、`claude` と `claude-rules` のブロックをコンテナ内の仮のホームディレクトリに適用して検証します。
実行した端末の `~/.claude` は変更されません。他のブロックは、パッケージの導入を伴うため自動テストの対象外です。

## 端末ごとの設定

- WSL のキャッシュを別ドライブに置く場合は、書き込み可能なディレクトリを HOMEBREW_CACHE に指定します。
