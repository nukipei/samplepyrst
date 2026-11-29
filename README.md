# samplepyrst

Rust（PyO3）で書いたアルゴリズムを Python ライブラリとして提供するための雛形です。
Claude Code に実装を任せることを前提に、完了条件となるチェックコマンド、CLAUDE.md、権限設定、hook を用意しています。

## ブランチ

- `main`：雛形のみ（`hello()` 関数と最小のテスト）
- `example`：Claude Code に bitDP で巡回セールスマン問題を解く `solve` を実装させた結果

## 必要なもの

WSL2 上の Ubuntu 26.04 で動作を確認しています。

- [rustup](https://rustup.rs/)
- [uv](https://docs.astral.sh/uv/)
- `build-essential`（`sudo apt install build-essential`）
- [Claude Code](https://code.claude.com/docs)（実装を任せる場合）

## 使い方

```bash
git clone https://github.com/nukipei/samplepyrst.git
cd samplepyrst
uv sync
```

`uv sync` で開発用のツールが入り、Rust の拡張モジュールがビルドされます。Python は uv が自動でダウンロードします（`.python-version` で 3.15 を指定）。以降は `uv run` が `.rs` の変更を検知して自動で再ビルドします。

Claude Code はプロジェクト直下で起動します。

```bash
claude
```

## チェック

次のコマンドがすべて通ることを完了条件にしています（CLAUDE.md にも同じものを書いています）。

```bash
cargo fmt --check
uv run cargo clippy --all-targets -- -D warnings
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run python -m mypy.stubtest samplepyrst._core --allowlist .mypy-stubtest-allowlist
uv run pytest
```

## 配布用 wheel のビルド

```bash
uv run maturin build --release --sdist --zig --compatibility manylinux_2_17 --out dist
```

PyPI にアップロードできる manylinux 形式の wheel が `dist/` にできます。Stable ABI（abi3）を使っているので、`cp311-abi3` の wheel 1つで Python 3.11〜3.15 に対応します。

## 構成

```
samplepyrst/
├── .claude/settings.json      # Claude Code の権限設定と hook
├── CLAUDE.md                  # Claude Code 向けのルール（完了条件など）
├── Cargo.toml                 # Rust の設定（PyO3、lint）
├── pyproject.toml             # Python の設定（maturin、uv、ruff、mypy、pytest）
├── rust-toolchain.toml        # rustfmt と clippy を自動で入れる
├── .mypy-stubtest-allowlist   # 型スタブチェックの除外リスト
├── src/lib.rs                 # Rust の実装
├── python/samplepyrst/        # Python パッケージ（__init__.py、型スタブ _core.pyi）
└── tests/                     # pytest のテスト
```
