# AGENTS.md

aoiro-note.com（個人事業主の青色申告と会計ソフトの実務メモ）のHugoサイト。記事を足す人も、見た目を直す人も、最初にここを読む。

## 公開のしかた

- mainに入れると、GitHub Actionsが自動で本番に公開する（`.github/workflows/deploy.yml`）。所要は1〜2分
- main以外のブランチに入れると、本番とは別の確認用URLに公開する
- **Cloudflare Pagesへ直接アップロードしない。** `wrangler pages deploy` や管理画面からのアップロードをすると、本番が古い見た目に戻る
- 作業の前に必ず `git pull --rebase origin main` をする。強制push（`--force`）はしない

## 記事を足す

触ってよいのは `content/articles/` だけ。見た目のファイルは変えない。

1. `git pull --rebase origin main`
2. `content/articles/<英小文字とハイフン>.md` を1つ足す
3. コミットしてmainにpushする。ビルドもアップロードも要らない

フロントマターは次のとおり。`categories` は必ず1つ書く（書かないと一覧の「そのほか」に入る）。

```yaml
---
title: "大きく出す前半：小さく出す後半"
description: "検索結果に出る説明文"
date: 2026-12-22          # 日本時間。未来の日付にすると公開されない
summary: "一覧に出る1〜2文"
authorline: "（既存の記事と同じ）"
disclosure: "（既存の記事と同じ広告表記）"
toc: true
categories: ["keihi"]     # kaigyo software keihi kojo zeikin shinkoku のどれか1つ
tags: ["消費税"]          # 任意。既存のタグを優先する
lastmod: 2027-01-10       # 任意。中身を直したときだけ書く。更新日として表示される
---
```

- 本文は `<div class="conclusion">` の要点から始める。開いて最初の1画面で答えが分かるようにする
- 見出しは `##` から始める。`#` は題名に使うので本文では使わない
- 題名の「：」の前が、共有画像に大きく出る。前半は20字以内がきれいに収まる
- 実際に試した記録を優先する。制度の一般解説より読まれている
- 制度や期限は国税庁などの一次情報で確かめ、料金は断定せず公式サイトに案内する

## 手元で確かめる

```
tools/build.sh                                       # 本番と同じ手順。public/ に出力し、公開前の確認まで行う
.venv/bin/hugo server                                # 1回 build.sh を動かした後のプレビュー
```

Hugoと周辺ツールのバージョンは `tools/requirements.txt` に固定してある。

## 構成

- `content/` 記事と固定ページ
- `data/flow.yaml` 分類の並び順と、トップに出す記事
- `data/season.yaml` トップの「いまやること」。月ごとに切り替わる
- `layouts/` テンプレート。`assets/css/main.css` 見た目。`assets/js/search.js` 検索
- `tools/prepare.py` 見出しの書体の絞り込みと、共有画像（`static/ogp/`）の生成
- `tools/check.py` 公開前の確認。エラーなら公開を止め、警告なら知らせるだけ
- `tools/flow.py` トップの図の生成。色や形を変えるときだけ使う
- 見た目の決まりは `DESIGN.md`

## 触らないもの

- `static/google0626e90b6e35666a.html`、`static/ads.txt`、`static/robots.txt`、`static/_redirects`、`static/export-data/`（ボット検出用。どこからも見えるリンクを張らない）
- `layouts/_default/baseof.html` のCloudflareの計測タグ、`layouts/partials/head.html` のAdSenseのタグ
- A8.netのリンクと、その横の1×1の画像。必ず対で残し、`rel="sponsored nofollow"` を付ける
- 公開済みの記事のファイル名（URLが変わる）
- `assets/gen/`、`static/ogp/`、`public/` は自動で作られるので、コミットしない
