# リプレイ共有・ログイン：引き継ぎメモ（2026-12-15）

## 今の状態
- リプレイ（第1段階：記録と3D再生）と動画の書き出し（第3段階）はテスト版に出ている（BUILD 526）
- リプレイ共有（第2段階）は作ってあるがサーバー未公開。`index.html` の `RP_SRV_ON=false` で「共有」ボタンを隠している
  - サーバー：`server/replay`（Cloudflare Worker `hardpoint-replay` + KV。`wrangler.toml` の KV の id は `REPLACE_WITH_KV_ID` のまま）
  - リプレイのコードは `index.html` の `/* ===== REPLAY BEGIN` 〜 `REPLAY END */` と `/* REPLAY CSS */`
- Cloudflare の API トークン（Workers 編集テンプレート + D1 編集）はユーザーが作成済み。環境 hard_point の Network secrets（ホスト api.cloudflare.com）に入れる途中

## 次にやること
1. トークンが使えるか確かめる（wrangler は CLOUDFLARE_API_TOKEN にダミー値を入れて使う。本物はプロキシが付ける）
2. `server/replay` で `npx wrangler kv namespace create REPLAYS` → id を wrangler.toml に → `npx wrangler deploy`
3. 本物のサーバーでアップロード・取得を確かめる → `RP_SRV_ON=true` にしてテスト版へ（BUILD を1つ上げる）
4. ログイン（Google・メール）：Firebase Authentication でログイン、セーブデータは hardpoint-notify の D1 に保存する案でユーザーと合意済み
   - 最初の画面に大きく「ゲストではじめる」、その下に小さく「Googleで続ける」「メールで続ける」
   - 今遊んでいる人には出さない。設定に「アカウント」を足す
   - データがぶつかったら、どちらを使うか選ばせる
   - ユーザーに Firebase の設定（プロジェクト作成、Google とメール/パスワードを有効、承認済みドメインに negiramen1922.github.io、ウェブアプリの firebaseConfig を教えてもらう）を順番に案内する
