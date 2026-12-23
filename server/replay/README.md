# hardpoint-replay

戦闘のリプレイを預かる Cloudflare Worker（KV に保存。30日で自動で消える）。

- `POST /r`（本文はリプレイのファイル .hpr そのもの）→ `{id, exp}`。同じ IP から1時間に20件まで、1件 8MB まで
- `GET /r/<id>` → リプレイのファイル。期限が切れると 404
- 一覧を出す仕組みはない。URL（id）を知っている人だけが見られる
- ゲームは `https://…/hard_point/?replay=<id>`（テスト版は `/test/?replay=<id>`）で開く

デプロイ：`npx wrangler kv namespace create REPLAYS` → 出た id を wrangler.toml の `REPLACE_WITH_KV_ID` に → `npx wrangler deploy`
