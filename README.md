# 歴史の交差点

**漫画で学ぶ 現代につながる国際関係史**

投票所に向かう家族、油田で働く人、離れて暮らす親子の視点から、外交の転換点をたどる日本語の静的サイトです。4コース、全26章、156コマを収録しています。

![カメラを手にする記者と各地の街並み](assets/art/hero.webp)

## 公開サイトを更新する

[歴史の交差点を開く](https://takuwanco.github.io/modern-history/) ・ [公開処理の履歴](https://github.com/takuwanco/modern-history/actions/workflows/pages.yml)

原稿や画像を変更して `main` にプッシュすると、GitHub Actions が教材を生成し、検査に合格したファイルだけを公開します。検査でエラーが出たときは、公開中の版がそのまま残ります。

公開元が `gh-pages` の `/ (root)` のときは、公開ジョブがこのブランチを更新します。公開完了は [pages build and deployment](https://github.com/takuwanco/modern-history/actions) の成功で確認できます。`gh-pages` の直接編集は次の公開で上書きされます。公開元が **GitHub Actions** のときは、同じ生成物を直接デプロイします。どちらの方式でも、追加の個人用アクセストークンは不要です。

## 別のリポジトリで GitHub Pages を使う

配布用と編集用のどちらか一方を使います。公開用のファイルだけを置く場合は方法 A、今後も原稿や図版を更新する場合は方法 B が便利です。

### 方法 A　完成した静的ファイルを置く

1. `modern-history-pages.zip` を展開します。
2. GitHub のリポジトリ（例 `modern-history`）の `main` ブランチ直下に、展開した **中身** を置きます。`index.html`、`.nojekyll`、`assets/`、4つのコースのフォルダなどが同じ階層に並ぶ状態でコミットします。
3. リポジトリの **Settings → Pages → Build and deployment → Source** で **Deploy from a branch** を選び、`main` と `/ (root)` を指定して保存します。
4. Pages の画面に表示された URL を開きます。

ZIP そのものを置いた場合や、親フォルダごと置いた場合は、サイトの先頭に `index.html` が見つかりません。画像とフォントを含めてファイル数が多いため、GitHub Desktop または Git で一括して追加すると簡単です。

### 方法 B　原稿から GitHub Actions で公開する

1. `modern-history-source.zip` を展開します。リポジトリ直下に `.github/workflows/pages.yml`、`assets/`、`content/`、`scripts/`、`tests/` などを置きます。隠しフォルダの `.github/` も含めます。
2. **Settings → Pages → Build and deployment → Source** で **GitHub Actions** を選びます。
3. `main` にプッシュします。先にプッシュしていた場合は、**Actions → Build and deploy history lessons → Run workflow** で `main` を指定して実行できます。
4. ワークフローが Python 3.12 で HTML を生成し、内部リンクや画像を検査して `public/` の中身を公開します。`public/` 自体は Git の管理対象外です。

公開先の例は `https://OWNER.github.io/modern-history/` です。`OWNER` は GitHub のユーザー名または組織名に置き換えます。まなび日和などから案内する場合は、公開後にこの URL を外部リンクとして使えます。教材は単独で動作します。

- [GitHub 公式の公開元設定](https://docs.github.com/ja/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [GitHub Pages のカスタムワークフロー](https://docs.github.com/ja/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## 手元で確認する

編集用の一式を展開したディレクトリで実行します。ビルドと静的検査には Python 3.11 以降の標準ライブラリだけを使います。

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

[http://127.0.0.1:8000/](http://127.0.0.1:8000/) を開きます。終了は Ctrl+C です。公開用 ZIP の場合は `index.html` のあるディレクトリで `python3 -m http.server 8000 --bind 127.0.0.1` だけを実行します。

## 収録した範囲

| コース | 本編 | 章数 | 現代への接続 | URL の先頭 |
| --- | --- | ---: | --- | --- |
| ロシアとウクライナ | 1917〜2022年 | 8 | 2022年秋〜2025年12月 | `russia-ukraine/` |
| 中国と台湾 | 1945〜2000年 | 6 | 2000年〜2024年5月 | `china-taiwan/` |
| アメリカとイラン | 1951〜2018年 | 6 | 2019年5月〜2025年9月 | `us-iran/` |
| アメリカとキューバ | 1952〜2015年 | 6 | 2016年3月〜2025年6月 | `us-cuba/` |

各コースの目次には前史と「現代への接続」を置いています。資料の最終確認日は2026年12月30日（日本時間）です。現在の戦況、制度、渡航条件の確認には、各機関が公表する最新情報をご利用ください。

### 読み方

- トップページからコースを選び、「順に学ぶ」で前史へ進みます。各章の末尾から次の章、最終章から「現代への接続」に進めます。
- `comics.html` では漫画の冒頭に直接移動できます。例は `russia-ukraine/revolution.html#comic` です。コマ番号の順に読み、コマを選ぶと拡大できます。拡大中は左右キーやスワイプでも移動できます。「文字で読む」で、場面説明、話者、セリフを表示します。
- `atlas.html` では年表から該当章に移動できます。「地域図」と「世界での位置」を切り替えられます。`russia-ukraine/crimea-and-donbas.html#boundaries` では、2014年3月末のクリミアに関する支配と主張の違いを図で読みます。
- `glossary.html` で52語の意味・読みと関連章を調べられます。虫眼鏡ボタンまたは `/` キーでサイト内を検索できます。検索や拡大表示を閉じるには Esc キーも使えます。
- `about.html` に制作方針、資料一覧、地図と書体の出典があります。各章で角括弧内の資料番号を押すと、その章の参照箇所を確認できます。

全35ページは個別の HTML です。JavaScript が無効でも、漫画、セリフ、年表、図、解説、用語、出典を読めます。JavaScript は検索、絞り込み、拡大表示などを補います。画像・地図・書体・検索データを同梱しています。外部資料を開くにはインターネット接続が必要です。

確認問題、採点、ログイン、データベース、サーバー側 API、外部解析はありません。教材は検索語、閲覧履歴、読了記録、しおりを保存しません。ブラウザ自体の履歴や配信サービスのアクセスログは各サービスの設定に従います。

## 原稿や図版を更新する

| 場所 | 役割 |
| --- | --- |
| `content/*.toml` | コースの前史・後日談、各章の漫画、並行年表、背景、要点、関連章 |
| `content/relations.txt` | 章 ID、当事者、矢印、相手、関係、時期、資料 ID |
| `content/glossary.txt` | 見出し語、読み、解説 |
| `content/sources.txt` | 資料 ID、発行主体、資料名、作成年など、参照箇所、外部 URL |
| `assets/panels/` | 1コマずつ分けた WebP 画像。例は `u1-1.webp` から `u1-6.webp` |
| `assets/art/`、`assets/maps/` | 表紙イラスト、地図の SVG |
| `assets/style.css`、`assets/site.js` | 紙面、端末別表示、印刷、閲覧操作 |
| `scripts/` | 原稿の読み込み、HTML と検索データの生成、検査 |
| `tests/browser.py` | 任意のブラウザ検査 |

原稿は UTF-8 です。`.txt` の列と TOML 内の複数行の各列は `|` で区切ります。漫画の `panels` は「時期・場面」「話者」「セリフまたは地の文」「画像の説明」の4列です。話者を `地の文` とするとナレーションになります。`basis` でコマ番号を根拠に結び付け、出典は `[S01]` の形式で指定します。

章の順番を変えても `id` と `slug` は維持してください。表示用の章番号は並び順から生成されます。既存の1章を編集するときは6コマ構成に合わせ、同じ ID の画像と関係図を確認します。画像の元の縦横比は 619×410 です。章数などを変更した場合はテストの想定値と紹介文も見直します。

原稿や資料を更新したら、出典と日付を再確認して `scripts/library.py` の `DATE` を更新します。生成した `public/` の直接編集は次のビルドで上書きされます。

### 任意のブラウザ検査

Python 用 Playwright と Chromium を使います。公開ワークフローの実行や読者の閲覧には不要です。

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 tests/browser.py
```

ルートと `/modern-history/` の両方で操作を確認し、16種類の画面幅で全ページの画像読み込みと横方向のはみ出しを検査します。`--quick` は画面幅の一括検査を省きます。`--directory` で公開用 ZIP の展開先も指定できます。別エンジン用に `--browser webkit` と `--browser firefox` があります。対象エンジンと OS 依存パッケージを各環境に合わせて用意してください。

### イラスト・地図・フォント

漫画と表紙はこの教材向けに AI で生成したイメージです。人物と会話は創作です。歴史上の出来事や文書の内容と区別し、背景となる資料を章ごとに掲載しています。

地図は [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) のパブリックドメインデータから作図しました。地名と都市の位置は `content/geography.json` にあります。地図を作り直す場合だけ、Shapely 2 と pyshp 3 を用意します。

- `scripts/geography.py` に、Natural Earth の Land・Lakes・Rivers and Lake Centerlines（各 1:50m）と Populated Places（1:10m）をそれぞれ `land.zip`、`lakes.zip`、`rivers.zip`、`cities.zip` として置いたフォルダのパスを渡します。
- `scripts/borders.py` には Admin 1 – States, Provinces（1:10m）の ZIP ファイルのパスを渡します。元データの版と URL は資料 M1〜M6 にあります。

同梱書体は [Noto Sans JP](assets/fonts/OFL-NotoSansJP.txt) と [Barlow Condensed](assets/fonts/OFL-BarlowCondensed.txt) のサブセットです。いずれも SIL Open Font License 1.1 です。新しい文字は端末の代替書体でも表示されます。日本語書体を再生成する場合は `fonttools[woff]` と [Noto Sans JP の可変フォント](https://github.com/google/fonts/tree/main/ofl/notosansjp) を用意し、`python3 scripts/subset_font.py 'NotoSansJP[wght].ttf'` を実行してから再ビルドしてください。
