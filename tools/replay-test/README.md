# リプレイのテスト（Playwright）

1. `bash tools/replay-test/mk-site.sh <出力フォルダ>` でテスト用のコピーを作り、8769番で配信する
2. 出力フォルダで（スクショ・動画はその場に出る）次のどれかを動かす。どれも DEAD CITY などに出撃 → 無敵 → わざと大破 → リプレイを開く
   - `node <repo>/tools/replay-test/history-download-import.js pc|mob`：戦歴から再生・ダウンロード・ファイルの読み込み
   - `node <repo>/tools/replay-test/boss.js deadcity|desert|harbor|canyon`：ボス戦まで進めて記録・再生（追従・上から）
   - `node <repo>/tools/replay-test/video.js pc|mob`：動画の書き出し（ダウンロードされた mp4 を ffprobe で調べる）
   - `node <repo>/tools/replay-test/share.js pc|mob`：共有（本物のサーバー https://hardpoint-replay.negiramen23.workers.dev を使う。ローカルで試すときは mk-site.sh の説明のとおり URL を差し替え、`server/replay` で `npx wrangler@3 dev --local --port 8787`）
- 描画は swiftshader（遅い）。localStorage に `t_rg_tut`・`t_rg_admin`・`t_rg_clr`・`rg_name`・`rg_impT`/`t_rg_impT` を入れて、チュートリアルやインプラントの案内を飛ばしている
