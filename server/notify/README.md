# hardpoint-notify

強化完了などの通知を送る Cloudflare Worker（D1 に予約を保存し、毎分の cron で Web Push を送る）。

- `POST /notify` `{id, at, sub}`：予約（同じ id は上書き）
- `DELETE /notify?id=…`：取り消し
- 通知には中身を載せない。ゲームのサービスワーカーが、何が完了したかを自分で覚えていて表示する
- 秘密鍵 `VAPID_PRIVATE`（JWK）は `wrangler secret put VAPID_PRIVATE` で登録する（リポジトリには置かない）

デプロイ：`npx wrangler d1 create hardpoint-notify` → database_id を wrangler.toml に → `npx wrangler d1 execute hardpoint-notify --remote --file schema.sql` → `npx wrangler deploy`
