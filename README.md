# builder

builder_for_mac と builder_for_ubuntu を統合した、ローカル開発端末用の Ansible 設定です。
macOS と Ubuntu（WSL2 を含む）のどちらを構築するか、コマンドで指定します。
タグなしで tools、apps、vim を順に実行します。個別実行には --tags を使います。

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
ansible.cfg が inventory/hosts.yml を読み込みます。実機と指定が異なる場合は変更前に停止します。
workstation.yml は両 OS が共有する内部処理です。

**初回実行前に**、既存の `~/.vimrc` はバックアップなしで上書きされるため、必要なら退避してください。Ubuntu で旧 Cask の `claude-code` を使っている場合は、下記の切り替え手順を先に確認してください。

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
| 共通 | Git、gh、Vim、Deno、Docker CLI、Compose、AWS CLI、Go、Rust、uv、fnm、jq など |
| Mac | Colima、Lima guest agents、zsh-completions |
| Ubuntu | HashiCorp tap と Terraform |
| 共通の apps | `claude-code@latest`、`codex` |
| Mac の apps | cmux、Chrome、VS Code、Tailscale など |

両 OS で Cask 名は `claude-code@latest` に統一しています。
Ubuntu で `brew list --cask` に `claude-code` がある場合は、初回のみ以下の順に切り替えます。
既存 Cask の削除は自動化していません。

```sh
brew uninstall --cask claude-code
ansible-playbook ubuntu.yml --tags apps
```

スマホからの操作には [Claude Code Remote Control](https://code.claude.com/docs/en/remote-control) や [Codex on mobile](https://developers.openai.com/codex/remote) を利用できます。
[非公開ネットワーク用の tailscale-app](https://formulae.brew.sh/cask/tailscale-app) は macOS 専用です。WSL2 では [Windows 向けの手順](https://tailscale.com/docs/install/windows/wsl2) を参照してください。

```sh
# macOS 個別
ansible-playbook mac.yml --tags tools
ansible-playbook mac.yml --tags apps
ansible-playbook mac.yml --tags vim

# Ubuntu / WSL2 個別
ansible-playbook ubuntu.yml --tags tools
ansible-playbook ubuntu.yml --tags apps
ansible-playbook ubuntu.yml --tags vim
```

### Mac の管理者認証

タグなし、`--tags all`、または apps を含むタグ指定で実行すると、apps の開始時に
現在のユーザーの sudo パスワードを1回、非表示で入力します。対話端末から実行してください。
対象がすべて導入済みでも入力を求めます。空入力の場合は Cask の処理前に停止します。
tools 単独、vim 単独、Ubuntu、`--check` ではこの入力はありません。
`-K` は不要です。パスワードは Ansible のログに出さず、Homebrew Cask モジュールに渡します。
モジュールは実行時に権限 0700 の一時スクリプトを作成し、処理終了時に削除します。
個別アプリの GUI 承認やシステム設定の許可は別途必要になる場合があります。

## Vim の移行

vim 単独で実行する場合は先に tools を導入してください。Antares を取得し、~/.vim/setting を
このリポジトリへリンクします。旧リンクは切り替わります。実ディレクトリの場合は先に退避してください。
vim の処理では `~/.vimrc` をバックアップなしで上書きします。リポジトリ移動後は再適用してください。

dpp、ddc、ddu、denops を共通化しました。補完は Mac 版を基に、履歴は環境変数 HISTFILE を優先し、
未設定時はシェル別に選びます。クリップボード連携は対応する Vim で有効になります。

## 端末ごとの設定

- Mac で新しく Docker を使う場合は colima start を実行します。既存のプロファイルを使う場合は colima start --profile x64 などで起動し、docker context ls で確認します。
- Ubuntu では Docker CLI の接続先として別途 Docker Engine または WSL 連携済みの Docker Desktop を用意してください。
- WSL のキャッシュを別ドライブに置く場合は、書き込み可能なディレクトリを HOMEBREW_CACHE に指定します。
- fnm の自動切替を使う場合は zsh なら `eval "$(fnm env --use-on-cd --shell zsh)"` を ~/.zshrc に追加します。bash はシェル名を bash に変えて ~/.bashrc に追加します。
