# みーにと自己紹介

- リンク集がほしかった 

## URL
https://profile.mini-hiori.info/

## 更新方法
`docs/*.html` と `docs/sitemap.xml` は `build.py` が生成するので、直接編集せず元のファイルを編集する

| 変えたいもの | 編集するファイル |
| --- | --- |
| works | `docs/data/works.csv` |
| ABOUT / LINKS の本文 | `src/pages/*.html` |
| ヘッダー・フッター・メタ情報 | `src/layout.html`(タイトルと説明文は `build.py`) |
| 見た目 | `src/style.css` |

タイトル「みーにと自己紹介」の文字を変える場合は、フォントに含まれる文字も変える必要がある。
`https://fonts.googleapis.com/css2?family=RocknRoll+One&text=新しいタイトル` をブラウザで開き、
CSS内のURLのファイルを `src/fonts/rocknroll-one-title.woff2` に上書きする

1. `serve.bat` を実行すると、生成したうえで http://localhost:8080 で確認できる(生成だけなら `python build.py`)
2. 元のファイルと生成された `docs/` をまとめてコミットする

生成を忘れて master に push した場合は、GitHub Actions(`.github/workflows/build.yml`)が生成してコミットする

## 元ネタ
http://orderedlist.github.com/minimal/

## ライセンス
CC BY-SA3.0に従います
http://creativecommons.org/licenses/by-sa/3.0/
