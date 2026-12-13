# CLAUDE.md（aizawanotes-site）

アイザワノーツ合同会社／相澤直人のホームページ（https://www.aizawanotes.com/ 予定）のソースです。
HTML と CSS だけの静的サイトで、更新はすべて Claude が行います。

## 大事な決まり

- **このリポジトリは公開（Public）にする前提です。** サイトに載せてよい公開情報しか置かない。
  - 住所（区より細かいもの）、電話番号、謝礼・料金、社員数・役員名、取引金融機関、他の方の連絡先、パスワードは書かない。
  - `ai-brain` の中身（日記・メモ）は絶対に持ち込まない。
- プロフィール文は `ai-aizawanotes` の `profile/profile_ja.md`（英語は `profile_en.md`）が正本。変えるときは正本に合わせる。
- 文章を書くときは `ai-aizawanotes` の `profile/style-guide.md` に沿う。
- 経緯や決めたことの記録は `ai-aizawanotes` の `zatsumu/案件/2026-12-13_自社_ホームページの一本化/README.md`。

## 作り

- 各ページは `フォルダ/index.html`。リンクは相対パスで、`index.html` まで書く。
- 共通のヘッダーとフッターは `tools/layout.py` が持っていて、各ページの `<!-- header -->…<!-- /header -->` と `<!-- footer -->…<!-- /footer -->` の間を書き換える。メニューを変えたら `python3 tools/layout.py` を実行する。
- 見た目は `assets/css/style.css` だけ。画像は `assets/img/`（トップ写真は ©Studio Symgraph。クレジットを消さない）。
- 「［ ］」で囲んだところは、まだ決まっていない仮の文字。公開前にすべて埋める。

## 更新の流れ

- 直人か美紀から「お知らせに○○を足して」などと頼まれたら、`news/index.html`（とトップの NEWS 欄）を書き換える。
- 確認は手元で `python3 -m http.server` を立てて、パソコン幅とスマホ幅で見る。
- 作業が終わったら、コミット → プッシュ → プルリクエスト → `main` へのマージまで行う。
