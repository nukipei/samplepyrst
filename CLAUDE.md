# samplepyrst

Rust（PyO3）で実装したアルゴリズムを Python ライブラリとして提供する。

## 完了条件

- Python に公開する機能を追加・変更したら、その振る舞いを確かめる pytest のテストを `tests/` に追加する
- そのうえで、以下をすべて実行して通ることを確認する
  - `cargo fmt --check`
  - `uv run cargo clippy --all-targets -- -D warnings`
  - `uv run ruff check .`
  - `uv run ruff format --check .`
  - `uv run mypy`
  - `uv run python -m mypy.stubtest samplepyrst._core --allowlist .mypy-stubtest-allowlist`
  - `uv run pytest`
- チェックは1つずつ実行し、終了コードで成否を判断する。`| tail` などのパイプでつなぐと、失敗しても終了コードが隠れるため

## Rust と Python の境界

- Python に公開する Rust の関数を追加・変更したら、`python/samplepyrst/_core.pyi`（型スタブ）と `__init__.py`（再エクスポートと `__all__`）も更新する

## この環境での注意

- 応答や作業の説明は日本語で書く
- テストは pytest で書き、Rust の単体テスト（`#[cfg(test)]`）は書かない。テストは利用者と同じ Python の API から行う
- cargo は `uv run cargo ...` で実行する。素の cargo と混在させると、PyO3 が毎回再コンパイルされるため
- ビルドは uv に任せる（`uv run` が `.rs` の変更を検知して再ビルドする）。`maturin develop` は uv のインストールと競合し、`cargo build --release` は PyO3 の再コンパイルを招くため使わない
- 配布用の wheel は `uv run maturin build --release --sdist --zig --compatibility manylinux_2_17 --out dist` で作る。`uv build` だと PyPI に上げられない `linux_x86_64` の wheel になるため
- Python は `uv run python ...` で実行し、システムの `python3` は使わない。`.venv` に入ったこのパッケージや開発用の Python（3.15）が使われないため
- ファイルの作成・編集は Edit / Write ツールで行い、シェルのリダイレクトやヒアドキュメントでは書かない。整形の hook は Edit / Write のときだけ動くため
