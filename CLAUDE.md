# Claude 向けの作業規則

## 作業の規則
- 作業の進め方・確かめ方・Issue・コミットの規則は app-dev-workflow スキルに従う。ここにはこのリポジトリ固有のことだけを書く。
- コミットの作者・コミッタは `kotaooka <115392256+kotaooka@users.noreply.github.com>`。コミット前にこのリポジトリで次を実行する。
  ```
  git config user.name "kotaooka"
  git config user.email "115392256+kotaooka@users.noreply.github.com"
  ```

## 作業の前に
- `DEVELOPMENT.md` を読む（ファイル構成・単位・実装のメモ・公開の手順がある）。
- 画面は通販サイト風の見た目（濃紺のヘッダー、白いカード、黄色の丸いボタン）。配色は `index.html` の `:root` の変数にまとめている。Amazon のロゴ・マーク・商標の文字の図案は使わない。

## push する前に（CI と同じ確認。すべて通るまで push しない）
```
pip install markdown
python tools/build.py && git diff --exit-code index.html
node tests/test.js
```
- `git diff --exit-code` は埋め込みが最新かの確認。`python tools/build.py` で差分が出たら、その結果をコミットに含める。

## 検算の原則
- 期待値は規格の表・公表資料・独立した実装（別の言語・ライブラリで計算した値）の値にする。Claude 自身が計算した値を期待値にしない。
- 計算を変えたら、README の「計算の検証」（出典・照合件数・最大の差）を実際の結果に合わせて直す。

## 公開ファイルを更新したとき
- 公開しているファイル（ページ・JS・アイコン・文言）を変えたら `sw.js` の `VERSION` を上げる。上げないと PWA で古い版が残る。
- 公開に新しいファイルを加えたら `sw.js` の `ASSETS` にも足す。
- 見た目を変えたら `docs/screenshots/` と `og.png` を撮り直す（手順は DEVELOPMENT.md の「ツールの使い方」）。
  撮るのは「例を入れる」の架空のデータだけにし、自分の注文履歴を読み込んだ画面は撮らない。
