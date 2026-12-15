# 引き継ぎ資料：リプレイ共有の公開とログイン（2026-12-15）

新しいセッションは、まずこの資料と `CLAUDE.md` を読むこと。

---

## 0. ユーザーとのやりとりの決まり（大事）

- 返事は日本語。短く、分かりやすく
- **読み違い・雑な言い方・やっていない確認を「確認した」と書くこと・頼まれていない付け足しを、とても嫌う**
  - 意味があいまいな指示は、作業の前に聞き返す（例：「更新内容角にして」は「更新内容を書いて」ではなく「別のチャットの変更を把握しろ」の意味だった）
  - ユーザーの書いた文章はそのまま使う
  - 頼まれた範囲だけを公開する
- 本番（`main`）へは、ユーザーが「公開」と言うまで絶対に push しない
- 秘密の値（Cloudflare のトークン、`VAPID_PRIVATE` など）は表示しない・書かない・commit しない。チャットに貼らせない
- ユーザーは設定画面を日本語表示で使っている。手順は日本語のボタン名で、1段ずつ案内する（一度にたくさん書くと混乱する）

## 1. 作業の流れ（`CLAUDE.md` のとおり）

1. 作業ブランチで変更して commit
2. `test` ブランチへマージして push
   - 衝突したときの直し方
     - `index.html`：基本は test 側を残す
     - `CHANGES.md`：両方残す
     - `docs/spec.md`：重複なく両方
3. `const BUILD=` を1つ上げて commit し、test へ push
   - 今のテスト版は 526。別のチャットも上げるので、push の前に必ず確かめる
4. Pages の反映は `gh api repos/negiramen1922/hard_point/actions/runs` で確認
5. 公開するときは、ユーザーの「公開」のあとで
   - `news.json` の先頭にお知らせを1件足す
   - `CHANGES.md` の「未公開」を公開日の見出しへ移す
   - BUILD を上げて test へ push → `git push origin test:main`

- **別のチャットも同時に test / main へ push している**（新しいパーツ、RUST CANYON、インプラント、強化カードなど）
  - マージのあと、自分の `CHANGES.md` の行が「未公開」の下にあるか確かめる
  - 別のチャットが自分のコードを直していることがある（例：リプレイの「戻る」の音を `uiBack` に変えた）。消さない
- 変更のあとは Playwright で、PC（1280×720）とスマホ横（844×390）の両方で動かして確かめる

## 2. リプレイの今の状態

| 段階 | 中身 | 状態 |
|---|---|---|
| 1 | 出撃から終わりまでを記録して、ゲームの中で3Dで再生 | テスト版に出ている |
| 2 | サーバーに上げて URL で共有（URL を知っている人だけ・30日） | 作ってあるが**サーバー未公開**。`RP_SRV_ON=false` で「共有」ボタンを隠している |
| 3 | 好きな視点のまま動画（mp4）に書き出す | テスト版に出ている |

- 再生の視点：自分視点／自由／追従（自機・ボス・敵を切り替え）／上から
- 再生の操作：一時停止・±5秒・シーク・速度
- 端末には最新5件を保存。`.hpr` ファイルでダウンロード・読み込みもできる
- 本番では動かない（`const WIP={replay:true,…}`。`rpOk()` が `!(WIP.replay&&!window.HP_TEST)`）

### コードの場所

- `index.html`
  - JS：`/* ===== REPLAY BEGIN` 〜 `/* ===== REPLAY END ===== */`（`function loop(t){` の前）
  - CSS：`/* REPLAY CSS */` 〜 `/* REPLAY CSS END */`
  - HTML：`<div id="rpW">`（`<div id="over">` の前）
  - 前のセッションは scratchpad の注入スクリプトで書き込んでいたが、それはもうない。**これからは `index.html` を直接直す**
- 主な関数
  - 記録：`rpStart` / `rpSample` / `rpTick` / `rpEnd`
  - 保存：`rpPack` / `rpUnpack`（"HPR2" 形式・gzip）、`rpStore` / `rpLoad`（IndexedDB）、`rpDownload`
  - 再生：`rpOpen` / `rpClose` / `rpFrame` / `rpApply` / `rpCam`
  - 共有：`rpUpload` / `rpShare` / `rpOpenShared`（`?replay=<id>`）。サーバーは `RP_SRV='https://hardpoint-replay.negiramen23.workers.dev'`
  - 動画：`rpVrStart` / `rpVrDraw` / `rpVrStop`（MediaRecorder。録画中は実時間で進める）
- 記録のしくみ
  - マップ・機体・敵は、ゲームの関数（`buildLevel` / `buildMech` / `spawn`）を同じ乱数で呼び直して作る
  - それ以外の物は、位置・向き・見え方の変化を毎秒20回だけ保存する
  - ゲームのモデル（`MESH`・`WGC`・`WPT`）は名前で参照する
- テスト：`tools/replay-test/README.md` を見る

### 気になっている所（未対応）

- 追従でボスのすぐ後ろにカメラが来たとき、足もとに灰色の四角い影が見えることがある
- 動画は確認用の環境だと VP9 の .mp4 になった。普通の Chrome や iPhone の Safari での形式は未確認

## 3. 次にやること（ユーザーと「1から順番に」と決めた）

### 1. Cloudflare（いまここ）

- ユーザーは Cloudflare の API トークンを作成済み
  - 「Cloudflare Workers を編集する」テンプレート + D1 の「編集」
  - ゾーン ポリシーは消したか「すべてのゾーン」
- 前のセッションでは、入力フォームからの保存が失敗した（会話が長すぎたため）
  - **新しいセッションで `request_credential`（ホスト `api.cloudflare.com`、bearer）を使ってトークンを保存してもらう**
  - チャットには貼らせない
- 保存できたら、次の順で進める
  1. トークンが使えるか確かめる
     - wrangler は `CLOUDFLARE_API_TOKEN` にダミー値を入れて動かす。本物のトークンはプロキシが付ける
     - wrangler 3 系を使う（`npx wrangler@3`）
     - `sparrow.cloudflare.com` と `workers.cloudflare.com` には繋がらないが、動作に支障はない
  2. `server/replay` で次を実行する
     - `npx wrangler@3 kv namespace create REPLAYS`
     - 出た id を `wrangler.toml` の `REPLACE_WITH_KV_ID` に入れる
     - `npx wrangler@3 deploy`
  3. 本物のサーバーで、アップロード（`POST /r`）と取得（`GET /r/<id>`）を確かめる
  4. `RP_SRV_ON=true` にして、`tools/replay-test/share.js` で確かめてからテスト版へ（BUILD を上げる）
     - 本物のサーバーを使うときは URL の差し替えはいらない
  5. `docs/spec.md` と `CHANGES.md` の「共有はサーバーの準備ができるまで出していない」を直す

- サーバーの中身（`server/replay/src/index.js`）
  - `POST /r`：本文は .hpr。gzip で始まるか確かめる。8MB まで。同じ IP から1時間に20件まで。30日で消える
  - `GET /r/<id>`：ファイルを返す。ヘッダー `X-Expires` に消える時刻
  - 一覧を出す仕組みはない

### 2. ログイン（Google・メール）：ユーザーと合意済みの案

- ログインは **Firebase Authentication** に任せる（Google と「メール / パスワード」）
- セーブデータは今の Cloudflare の **hardpoint-notify**（D1）にアカウントごとに保存する
  - Worker で Firebase の ID トークンを確かめる
  - 今の引き継ぎコード（`/xfer/new`・`/xfer/use`）と同じサーバー
- **「ゲストではじめる」をしやすくしてから入れる**（ユーザーの条件）
  - 初めて開いたときの最初の画面に、大きく「ゲストではじめる」。押せばすぐ今まで通り始まる
  - その下に小さく「Googleで続ける」「メールで続ける」
  - 「ゲストで遊んだデータも、あとから設定でアカウントに保存できます」と添える
  - 今遊んでいる人には出さない。設定に「アカウント」を足す
- ログインするとできること
  - セーブデータが自動でアカウントに保存される
  - 別の端末でログインすると、同じデータの続きから遊べる
- データがぶつかったら、どちらを使うか選ばせる（両方の進み具合を並べる）
- はじめはテスト版だけ（`WIP`）
- ユーザーに案内する Firebase の設定（1段ずつ、日本語のボタン名で）
  1. console.firebase.google.com でプロジェクトを追加（Google アナリティクスはオフでよい）
  2. 「構築」→「Authentication」→「始める」→「ログイン方法」で「Google」と「メール / パスワード」を有効にする
  3. 「Authentication」→「設定」→「承認済みドメイン」に `negiramen1922.github.io` を追加
  4. 「プロジェクトの設定」→「マイアプリ」→ ウェブ（`</>`）のアプリを追加
  5. `firebaseConfig`（apiKey・authDomain・projectId・appId）を教えてもらう。公開してよい値なので、チャットに貼ってもらってよい
- この環境からは `www.gstatic.com` に繋がらない
  - Firebase の JS は npm から取って vendor に置く形にする
  - `*.googleapis.com` には繋がる

## 4. そのほか

- 通知サーバー `server/notify`（hardpoint-notify）も扱っている
  - D1 の予約・ランキング・引き継ぎコード
  - `VAPID_PRIVATE` は wrangler secret。リポジトリには置かない
- 作業ブランチは前のセッションでは `claude/clever-albattani-ruyg5b`
  - 新しいセッションは自分に割り当てられたブランチで、`origin/test` から始めればよい
