# hardpoint-notify

強化完了などの通知を送る Cloudflare Worker（D1 に予約を保存し、毎分の cron で Web Push を送る）。

- `POST /notify` `{id, at, sub}`：予約（同じ id は上書き）
- `DELETE /notify?id=…`：取り消し
- 通知には中身を載せない。ゲームのサービスワーカーが、何が完了したかを自分で覚えていて表示する
- `GET /save?env=test|prod`：アカウントのセーブ（`{at, data, sum}`、無ければ `{at:0}`）。ヘッダー `Authorization: Bearer <Firebase の ID トークン>` が要る
- `POST /save` `{env, data, sum, base, force}`：セーブを置く。`base` はこの端末が最後に同期したときの `at`。ほかの端末が先に置いていたら 409 `{conflict, at, sum}`（`force` で上書き）
- ID トークンは Google の公開鍵で確かめる（`FB_PROJECT` = Firebase のプロジェクト id）
- 秘密鍵 `VAPID_PRIVATE`（JWK）は `wrangler secret put VAPID_PRIVATE` で登録する（リポジトリには置かない）

デプロイ：`npx wrangler d1 create hardpoint-notify` → database_id を wrangler.toml に → `npx wrangler d1 execute hardpoint-notify --remote --file schema.sql` → `npx wrangler deploy`
