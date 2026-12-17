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

**初回実行前に**、既存の `~/.vimrc` はバックアップなしで上書きされるため、必要なら退避してください。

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
| 共通 | Git、gh、Vim、Deno、AWS CLI、Go、Rust、uv、fnm、jq など |
| Mac | Docker CLI、Compose、Colima、Lima guest agents、zsh-completions |
| Ubuntu | HashiCorp tap、Terraform、Docker Engine、Docker CLI、Compose、Buildx |
| 共通の apps | `claude-code@latest`、`codex` |
| Mac の apps | cmux、Chrome、VS Code、Tailscale など |

```sh
# macOS 個別
ansible-playbook mac.yml --tags tools
ansible-playbook mac.yml --tags apps
ansible-playbook mac.yml --tags vim
ansible-playbook mac.yml --tags zsh

# Ubuntu / WSL2 個別
ansible-playbook ubuntu.yml --tags tools
ansible-playbook ubuntu.yml --tags docker
ansible-playbook ubuntu.yml --tags apps
ansible-playbook ubuntu.yml --tags vim
```

### 管理者認証

管理者権限が必要なブロックを処理する場合は、現在のユーザーの sudo パスワードの入力が求められます。
対話端末から実行してください。対象がすべて導入済みでも入力を求めます。空入力の場合は処理前に停止します。
`-K` は不要です。パスワードは Ansible のログへ出さずにモジュールへ渡します。
モジュールは実行時に権限 0700 の一時スクリプトを作成し、処理終了時に削除します。
個別アプリの GUI 承認やシステム設定の許可は別途必要になる場合があります。

## 端末ごとの設定

- WSL のキャッシュを別ドライブに置く場合は、書き込み可能なディレクトリを HOMEBREW_CACHE に指定します。
