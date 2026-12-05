# 開発者向け情報（amazon-order-analyzer）

利用者向けの説明は [README.md](README.md) にあります。

## ファイル構成

```
index.html             画面（スタイルを含む）。解説は docs/explanation.md から埋め込む
js/amazon-order.js     読み込みと集計（CSV・ZIP の読み取り、CSV の種類の判定、カテゴリの推定、期間・タイムゾーン別の集計）。Node でも読み込み可
js/demo.js             「例を入れる」の架空のデータ（Amazon の CSV と同じ見出し）。Node でも読み込み可
js/app.js              画面処理（読み込み、グラフ、表、明細、テーマ、条件の保存、Service Worker の登録）
sw.js                  オフライン用のキャッシュ処理（Service Worker）
manifest.webmanifest   アプリとして追加するための設定
og.png                 SNS 共有用の画像（tools/screenshots.py で作る）
icons/                 アプリアイコン（tools/make_icons.py で作る）
docs/explanation.md    「解説」タブの原稿
docs/screenshots/      README 用のスクリーンショット（tools/screenshots.py で撮る）
tools/build.py         解説を index.html に埋め込む
tests/test.js          検算テスト
.github/workflows/     push 時の自動テスト
```

## 更新して公開するとき

- 解説を直すときは `docs/explanation.md` を編集し、`python tools/build.py`（`pip install markdown`）で index.html に埋め込んでください。埋め込み忘れは CI で検出します
- GitHub Pages は main ブランチのルートを公開しています

## 個人のデータを入れないために

- `.gitignore` で `*.zip`・`*.csv` と、Amazon の ZIP を展開したときのフォルダを除外しています。テストのデータは `tests/test.js` の中に書いた架空の値だけです
- 画面は読み込んだデータを localStorage にも IndexedDB にも保存しません。保存するのは `amazon-order-analyzer-inputs`（期間・タイムゾーン・タブ・明細の並べ方）だけです
- 外部の JS・解析タグは読み込みません（Google Fonts の CSS と字体だけ）

## テスト

```
node tests/test.js    # 不一致があれば終了コード 1
```

Node 18 以上（ZIP の deflate の展開に `DecompressionStream` を使うため）。

## 実装のメモ

- **CSV の種類**：ファイル名ではなく見出しで判定します（`detectKind`）。Order History は `Order ID`・`Product Name`・`Order Status` と `Total Amount`（古い形式は `Total Owed`）があるもの
- **ZIP**：中央ディレクトリを読み、`.csv` だけを取り出します。無圧縮（0）と deflate（8）、ZIP64 に対応。deflate は `DecompressionStream('deflate-raw')` で展開します
- **金額**：`Total Amount` は商品ごとの支払額（数量分、税・送料・割引込み）。`Shipment Item Subtotal` は出荷単位の値で、同じ出荷の商品で重複するので使いません
- **日時**：CSV は UTC。`Intl.DateTimeFormat` の `timeZone` で年・月・日・時・曜日に分けます
- **カテゴリ**：`DEPT`（部門 → 分類）を先に当て、部門が空なら `WORDS`（商品名の正規表現）を上から順に当てます。部門が Electronics でも、商品名がカメラ・オーディオなら先にそちらに分けます
- **プライム会費**：`PRIME`（月額・年間の会費と時点）。会費が変わったらここと解説・README を直します
- **入力の保存**：localStorage のキー `amazon-order-analyzer-inputs`。読み書きはすべて try/catch で囲み、保存できない環境でも動きます
- **テーマ**：QC Workbench の全ツールで共通のキー `qc-workbench-theme`

## ツールの使い方

### `tools/screenshots.py`

- README 用のスクリーンショットを撮り直す（docs/screenshots/ に保存）

```
pip install playwright && python -m playwright install chromium
npm pack @fontsource/biz-udpgothic @fontsource/ibm-plex-mono  → 展開したフォルダを FONT_DIR に置く
python -m http.server 8765   （リポジトリのルートで起動しておく）
python tools/screenshots.py [FONT_DIR]
```

- あわせて SNS 共有用の og.png（1200×630、地の色 #1d5c96）をリポジトリのルートに作る
- 画面に出すのは「例を入れる」の架空のデータだけ。自分の注文履歴を読み込んだ状態では撮らない
- 画面と同じ字体（BIZ UDPGothic・IBM Plex Mono）で撮るため、Google Fonts への要求を手元のフォントで返す

## テストの期待値の計算

テストの期待値の計算と根拠。`` の中はその期待値を使うテストのコード。

### `tests/test.js`

- `'use strict';`：検算テスト：CSV・ZIP の読み込みと、手で計算できる小さなデータでの集計。node tests/test.js
- `'use strict';`：公表値のある計算ではないので、期待値はこのファイルに書いたデータから手計算した値（コメントに計算を書く）
- `{`：---- CSV の読み込み ----
- `eq('金額 3 桁区切り', A.money('1,617'), 1617);`：---- 金額の読み取り ----
- `const H = ['ASIN', 'Currency', 'Department', 'Order Date', 'Order ID',`：---- テスト用の注文データ（Amazon の Order History.csv と同じ見出し） ----
- `['A1', 'JPY', 'Electronics', '2024-12-31T16:30:00Z', 'O1', 'Closed', 1`：ASIN, 通貨, 部門, 日時(UTC), 注文, 状態, 数, 状態, 名前, 合計, 単価, 税
- `['A1', 'JPY', 'Electronics', '2024-12-31T16:30:00Z', 'O1', 'Closed', 1`：JST 2025-01-01 01:30（水）
- `['A2', 'JPY', 'Kitchen', '2024-12-31T16:30:00Z', 'O1', 'Closed', 2, 'N`：同じ注文
- `['A1', 'JPY', 'Electronics', '2025-03-10T03:00:00Z', 'O2', 'Closed', 1`：JST 2025-03-10 12:00（月）
- `['A3', 'JPY', 'Not Available', '2025-03-20T11:00:00Z', 'O3', 'Closed',`：JST 20:00（木）、中古、部門なし→商品名でカメラ
- `['A1', 'JPY', 'Electronics', '2025-06-08T03:00:00Z', 'O4', 'Closed', 1`：合計なし→(1000+100)×1。JST 12:00（日）
- `['A4', 'JPY', 'Toy', '2025-07-01T03:00:00Z', 'O5', 'Cancelled', 1, 'Ne`：キャンセル→除外
- `['A5', 'USD', 'Book', '2025-07-02T03:00:00Z', 'O6', 'Closed', 1, 'New'`：別の通貨→除外
- `['A6', 'JPY', 'Health and Beauty', '2024-05-05T01:00:00Z', 'O7', 'Clos`：JST 2024-05-05 10:00（日）
- `['D4', '2025-02-11T12:00:00Z', 'ある電子書籍', 'Price Amount', '-990', 'JPY'`：返金
- `same('種類 注文', A.detectKind(A.parseCSV(ordersCsv).headers), 'orders');`：---- 種類の判定 ----
- `const NOW = new Date('2025-12-30T15:00:00Z');`：JST 2025-12-31 00:00
- `{`：---- 全期間 ----
- `eq('全期間 合計', r.kpi.total, 58580);`：有効 6 行：1100 + 4400 + 1100 + 50000 + 1100 + 880 = 58580
- `eq('注文の中央値', r.kpi.medianOrder, 1100);`：注文の合計 [5500, 1100, 50000, 1100, 880] の中央値 = 1100
- `eq('商品の中央値', r.kpi.medianItem, 1100);`：商品 [1100, 4400, 1100, 50000, 1100, 880] の中央値 = (1100 + 1100) / 2 = 1100
- `same('年別の年', r.yearly.map(y => y.year), [2024, 2025]);`：年別：2024 = 880（JST で 12/31 16:30Z は 2025 年）、2025 = 57700
- `eq('2025 年 デジタル', r.yearly[1].digital, 1200);`：デジタル 2025 = 600 + 600 + 990 − 990 = 1200
- `eq('1 時台', r.hour[1], 1); eq('12 時台', r.hour[12], 2); eq('20 時台', r.ho`：時間帯（注文ごと）：01 時 1、12 時 2、20 時 1、10 時 1
- `same('曜日', r.dow, [1, 0, 1, 1, 0, 0, 2]);`：曜日（0 = 月）：2025-01-01 水、03-10 月、03-20 木、06-08 日、2024-05-05 日
- `const c = Object.fromEntries(r.categories.map(x => [x.cat, x.amount]))`：カテゴリ：カメラ 50000、PC 3300、キッチン 4400、美容・健康 880
- `eq('リピート 件数', r.repeat.length, 1);`：リピート：A1 が 3 回、間隔 2025-01-01 01:30 → 03-10 12:00 → 06-08 12:00 JST
- `eq('リピート 間隔の中央値', r.repeat[0].interval, (68.4375 + 90) / 2, 1e-9);`：間隔：68.4375 日と 90 日の中央値 = 79.21875 日
- `eq('プライムの支払い回数', r.prime.payments, 2);`：プライム：基準日から 12 か月に 2 回 → 月額プラン、600 × 12 − 5900 = 1300
- `{`：---- 年を選ぶ ----
- `{`：---- 直近 12 か月（2024-12-31 00:00 JST 〜 2025-12-31 00:00 JST） ----
- `{`：---- タイムゾーンを変える（UTC では 12/31 16:30Z は 2024 年） ----
- `function makeZip(entries) {`：---- ZIP（無圧縮と deflate を 1 つずつ入れて作る） ----
- `const END = new Date('2025-12-31T00:00:00Z');`：---- デモデータ：同じ種から同じデータができ、読み込める ----
