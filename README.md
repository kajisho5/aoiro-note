# aoiro-note — 運用メモ

ドメイン: aoiro-note.com（Cloudflare Registrar）
形態: Hugo 静的サイト。記事は Markdown、見た目は layouts + assets/css/main.css。

## 構成
- `hugo.toml` — サイト設定（タイトル、メニュー、Markdown設定）
- `content/articles/*.md` — 記事。`content/about.md` などは固定ページ
- `data/` — 分類の並び順、トップに出す記事、月ごとの「いまやること」
- `layouts/`、`assets/` — テンプレート、CSS、検索、書体、ロゴ
- `tools/` — 公開前の準備（書体、共有画像）と確認

記事の書き方と守る決まりは [AGENTS.md](AGENTS.md)、見た目の決まりは [DESIGN.md](DESIGN.md) にある。

## 手元で確認する
```
tools/build.sh            # 本番と同じ手順で public/ に書き出し、公開前の確認まで行う
.venv/bin/hugo server     # http://localhost:1313 でプレビュー（1回 build.sh を動かした後）
```
必要なもの：Python 3.11以降。Hugoなどのツールは `tools/requirements.txt` のバージョンが自動で入る。

## 公開手順
mainにpushすると、GitHub Actionsが自動でCloudflare Pagesに公開する。Cloudflareへの直接アップロードはしない（見た目が古い状態に戻るため）。
公開用の鍵は [kajisho5/tower](https://github.com/kajisho5/tower) が用意し、期限の前に作り直す。

公開を1つ前に戻すとき：Cloudflareの管理画面 → Workers & Pages → aoiro-note → Deployments → 戻したい公開の「…」→ Rollback to this deployment

## ASP申込チェックリスト（サイト公開後）
- [ ] A8.net — 登録済み（パスワード再発行が先）。freee／マネーフォワード／弥生の提携申請
- [ ] もしもアフィリエイト — 新規登録。会計freeeは公式に A8 と もしも のみ（freee公式アフィリエイトページで確認 2026-11-01）。給与計算freee等はもしも限定
- [ ] バリューコマース / afb — 会計freeeの取り扱いはなし。MF／弥生の案件確認用
- [ ] 提携が通ったら、比較記事のCTAボタン（href="#" の3箇所＋TODOコメント）をアフィリンクに差し替える
- [ ] 開業freee を青色申告ガイド記事に設置

## 要確認・差し替えポイント
- 料金表：改定が多いため金額を断定せず「公式で確認」に寄せている。具体額を入れる場合は申込前に公式で再確認
- about の連絡先メール（公開準備中プレースホルダ）
- テーマ丸ごとの着せ替えも可能（layouts を差し替えるだけ。記事Markdownは無傷）

## 記事ネタ backlog（優先度順）
1. 会計freee 実体験レビュー（現場フリーランスの請求・入金管理フロー）※一次情報で最強の差別化
2. 開業届と青色申告承認申請の出し方（開業freee手順つき）
3. インボイス登録はすべきか（課税事業者選択の判断軸）
4. 源泉徴収される仕事の仕訳と確定申告での精算（実例ベース）
5. 事業用口座・カードの分け方（PayPay銀行など実口座ベース）
6. freee vs マネーフォワード 乗り換え体験／データ移行の注意点
7. 確定申告シーズンの作業カレンダー（1〜3月の実務フロー）
8. 経費になるもの・ならないもの（現場仕事の実例：交通費、機材、宿泊）
9. 電子帳簿保存法対応チェックリスト
10. 税理士に頼む場合の相場と、ソフトで完結できるラインの見極め
