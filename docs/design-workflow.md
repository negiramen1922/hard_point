# 機体デザインの見直し手順（引き継ぎメモ・2026-12-07 版）

全部のモデルを GPT のデザインで作り直している。**別のチャットで続きをするときは、まずこのファイルと `docs/redesign-list.md`（進み具合のチェックリスト）を読ませる。**
形・色の決まりは `docs/design-rules.md`、機体の設定は `docs/lore.md`、プロンプトの実例は `docs/design/gpt_inputs/prompts.md`。

---

## 1. 流れ（1体ずつ。この順番は飛ばさない）

| # | やること | 誰が | できるもの |
|---|---|---|---|
| 1 | **図形モデル**（箱・くさび・円柱）で形を決める。**必ずやる** | Claude → ユーザーが見て直す | `docs/design/gpt_inputs/<名前>_blockout.png` |
| 2 | GPT Image 2.5 用の**プロンプトを全文**で渡す | Claude | `prompts.md` に追記 |
| 3 | GPT で 2x2 の三面図を描く | ユーザー | 画像を**ファイルとして添付**してもらう |
| 4 | 4枚に切り分ける（正面・横・背面・斜め） | Claude | `docs/design/gemini/<名前>_vN_{front,right,back,q}.png` |
| 5 | Tripo で3D化（マルチビュー） | ユーザー | GLB を添付してもらう |
| 6 | ゲームに取り込み、テスト版に出す | Claude | `models/w_<id>2.json`、`WIP` のフラグ |
| 7 | テスト版で確認 →「公開」の合図で本番へ | ユーザー | |

1体終わるごとに `docs/redesign-list.md` の表を更新する（どの段階まで進んだかを共有するため）。

### 1-1. 図形モデル（`tools/design/shapes.html`）
- **まず今のゲームの形をそのままなぞる**（部品・大きさ・色を今のモデルと同じに）。決まり（`design-rules.md` のメーカーの特徴など）から見て変えたほうがよい所は、図形に入れる前に**案として言葉か別の画像で見せ、ユーザーが選んだものだけ入れる**。頼まれていない部品を勝手に足さない（2026-12-15、Gauss で勝手に部品を足して怒られた）
- `mkXxx()` を足して `window.shots` の表に1文字のキーで登録する（使用済みのキーとぶつけない。最近は `A`=Phantom v4、`B`=Phantom＋Dragonfly、`C`=Dragonfly v2）
- 撮影：`python3 -m http.server 8791 &` のあと `node tools/design/render.js <キー> 1024 1024` → `tools/design/out/<キー>_front|side|back|q.png` と `_sheet.png`
- **ボディはセットのドライブと一緒に見直す**（Vanguard／Strider、Phantom／Dragonfly、Legion／Quake、Dragoon／Slider、Bastion／Juggernaut、Lancelot／Chariot、Cerberus／Tarantula）。つないだ姿も撮って見せる
- 決まったら sheet を `docs/design/gpt_inputs/<名前>_blockout.png` に置く
- 向き：正面が +z、上が +y、**機体の右手側が -x**

### 1-2. プロンプト（GPT Image 2.5）
- ユーザーには**毎回プロンプトの全文**を渡す（`prompts.md` にも残す）。英語で書く
- **付ける画像は図形モデルの1枚だけ**（2026-12-16 ユーザー：2枚以上付けると、見本や別の形の絵もデザインの元にされて崩れる）。作り込みの量は文で書く
- **エイリアン（敵・ボス）は画像を付けず、文だけで描かせる**（2026-12-25 決まりとして明記。金コア泥棒 v1 は図形を付けたら球をそのままなぞった絵になり、ユーザー「そのまんま過ぎる」。RHINO・MEGATON・ハイブ・オオモノは文だけでうまくいった）。図形モデルは形を決める話し合い用。プロンプトには大きさの比（高さ・幅・脚の長さ）を文で書く。機体・武器・ドローンはこれまでどおり図形を1枚付ける
- 図形モデルが今の形をなぞっただけだと、GPT の絵も図形とほぼ同じになり、Tripo に払う意味がない（Gauss v1）。部品は図形モデルの段階で足して決める
- 型（`prompts.md` の各機体を写して直す）：
  - `Concept art turnaround sheet of ... 2x2 grid on plain white background: front view (top-left), right side view (top-right), back view (bottom-left), 3/4 front view (bottom-right). Same object, same scale and same height in all four views.`
  - `Do NOT trace it` ＋ 細部を足させる一文
  - 仕上げ：`cream armor plates on a dark gunmetal frame, orange accent stripes, small stenciled warning markings, battle-worn with scratches, chipped edges and grime`
  - 光の色（下の表）と `NO cyan or blue`（シアンの機体以外）
  - `Key layout (must match the blockout):` で部品を箇条書き。左右は「機体から見て」と「画像のどちら側か」を両方書く（GPT は左右を間違えやすい）
  - 最後に `Clean, even studio lighting, no strong shadows, no large text, no logos.`
- 汚れを足し直すだけなら「Edit the attached ... Keep EVERYTHING ... Only change the surface finish and the lights」の型（`prompts.md` の Vanguard 作り直し）

### 1-3. 切り分け
- 画像はチャットに**ファイルとして添付**してもらう（本文に貼った画像はファイルにならない）
- 原本を `docs/design/gemini/<名前>_vN_gpt.webp`（または `_sheet.jpg`）に置き、
  `python3 tools/design/split-sheet.py <原本> <名前>_vN docs/design/gemini`
  - 「touch edge」が出たら部品が切れている → `XT`／`XB`／`YM` で切れ目をずらす
- **横の図の向き**：機体の正面が画像の右を向いていれば RIGHT（Tripo の Right の枠）。左向きなら `_left.png` に名前を変えて Left の枠

### 1-4. Tripo の設定（ユーザーが操作）
- マルチビューから3D：正面・背面・横（Right か Left）・斜め の4枚
- **H3.5、テクスチャ 2K、ライティング除去オン、ポリゴン 20000**。**武器は ポリゴン 10000・テクスチャ 2K**（取り込みは `glb2model.py <glb> <json> 2048`）。パーツ分け・ウルトラメッシュ・PBR はオフ。1回 40クレジット（Pro プラン 2000クレジット）
- 書き出しは GLB

### 1-5. ゲームへの取り込み（Claude）
1. GLB を `docs/design/tripo/<名前>_vN_hd.glb` に保存
2. `python3 tools/glb2model.py <glb> <作業フォルダ>/w_<id>2.json`（1つの `body` になる）
3. 位置を測る：`python3 tools/design/grid-view.py <json> front|side|back|top <png>`（0.1 刻みのグリッド付き）で関節・武器の付け根・腰の取り付け口を読む
4. 動く部品を切り分ける（必要なとき）
   | 道具 | 使いどころ | 使った例 |
   |---|---|---|
   | `tools/split-legs.py` | 2脚：腰＋太もも・すね | Strider v5 `.65 0 .12 .1 .55 .3 .3 .05` |
   | `tools/split-rev.py` | 逆関節：腰＋太もも・すね・中足 | Quake v1 |
   | `tools/split-spider.py` | 多脚（中心から放射状）：胴＋脚ごとのもも・すね | Tarantula v1 `'[[±42.6,.42,.18,.73,.42],[±90,.38,.2,.7,.43],[±137.1,…]]'` |
   | `tools/split-horse.py` | 4脚（馬）：胴＋脚ごとのもも・すね | Chariot v2 `'{"FR":[-.41,.3,.62,-.28,.68,.22,.95],"FL":[.41,…],"BR":[-.4,.3,-.45,-.28,-.44,-.7,-.1],"BL":[.4,…]}'` |
   | `tools/split-wheel-legs.py` | 車輪付き2脚：骨ごと＋車輪 | Slider v1（設定は 4 章） |
   | `tools/split-jets.py` | 4隅のジェット | Dragonfly v2 `0.575 0.09` |
   | `tools/split-gun.py` | 銃：本体・銃身・ドラム | Tempest／Squall |
   | `tools/creature-model.py` | エイリアン：同じデザインの新しい GLB に、古いモデルの動き（rig：脚の重み・歩く位相・尻尾/袋・頭）を近い頂点から写す。`LEGS=old` で脚ごとに古い脚と同じ位相 | Surtling `drone2`（turn 0・5000）、Garm `hound2`（turn 90・6000・`LEGS=4`）、NORN QUEEN `spider2`（turn 0・`LEGS=old`） |
   | `tools/decimate-model.py` | ポリゴンを減らす（テクスチャはそのまま。平らな面の多い物は模様が崩れやすいので見比べて決める） | DEAD CITY の小物、ビル・バリケードの遠景用 `w_<k>L` |
   | `tools/wp-frame.py` | 武器：ゲームの武器の座標（銃口 +z、z -1〜0）に置き直し、動く部品を箱で切り出す。`rc`（r を測る軸をずらす）・`more`（箱を足す）・`cyl`（斜めの円柱で切る＝タンク） | 作り直した武器11本（設定は 4 章）、Ion・Nova（`docs/design/tripo/<名前>_v1_parts.json`） |
   | `tools/design/cut-box.py`・`tools/design/cap-holes.py` | Tripo が作った余計な部分（箱の中の三角形）を消し、あいた穴を1色でふさぐ。できた json は `creature-model.py` にそのまま渡せる | 大型Ullr の背中にできた2つ目の頭 `"-0.16,0.16,0.72,1.01,-0.62,-0.05"`、ふた `"-0.4,0.4,0.6,1.1,-0.8,0.2" "0.15,0.6,-0.45"` → `docs/design/tripo/oo_ullr_v1_fixed.json` |
   | `tools/split-box.py` | 箱の中の三角形を別部品に（扉・ビーコンなど） | Phantom のビーコン `body bcn -0.1,0.1,0.44,1,-0.45,-0.2 0,0.44,-0.33` |
5. 光らせる：`python3 tools/add-glow.py <json> amber|red|cyan|blue|lime|magenta 1.2`（光の色は下の表）。GPT が水色で描いたライトは、先にテクスチャをアンバーに塗り替える（Vanguard v6 でやった）
6. 軽量化（**1回だけ**。もう一度かけると画質が落ちる）：作業フォルダに新しいファイルだけを置いて `python3 tools/compress-models.py <作業フォルダ> <出力フォルダ> 80 80` → `models/` へコピー
7. `index.html` に登録：`MODEL_ALL`、`WIP_MODELS`（フラグ → id）、`PAINT_IDS`、`const WIP` にフラグ `xxx2Model:true`
8. コードを書く：ボディは `xxxSculpt(n)` で古い形を隠してモデルを足す（`VG2` などの定数に 大きさ・高さ・武器の位置）。ドライブは脚のビルダーで関節の位置を合わせ、腰の高さを返す。`HP_TEST&&WIP.xxx2Model&&MD.w_xxx2` のときだけ新しいモデルを使う
9. 見る：`node tools/design/ingame-shot.js '{"B":"std","G":"bip","L":"twin","R":"twin"}' <出力の頭>`（4方向。`PRE` で脚を曲げるなどもできる。使い方はファイルの頭）。**浮いた部品がないか、武器の付く位置、腰とボディのつながり**を見る
10. 動作チェック：`node tools/design/check-play.js '<同じcfg>' <出力フォルダ>` → PC とスマホ横向きの両方で `"st":"play"` と `no errors`
11. `BUILD` を1つ上げ、`CHANGES.md` の「未公開 → テスト版だけのもの」に1行、`docs/redesign-list.md` の表を更新 → 作業ブランチに commit → `test` に merge して push
12. ユーザーにテスト版の画像を送って報告。**本番（main）へは「公開」の合図があるまで出さない**。公開するときは `WIP` のフラグを外し、古いモデル（`w_vang` など）と置き換える

---

## 2. 見た目の決まり（ユーザーと決めたこと）

- 仕上げ：**クリームの装甲＋暗いガンメタルの骨組み＋オレンジのアクセント**、汚れは「ほどほど」（使い込んだ量産機。壊れてはいない）
- 大きなロゴは描かせない（ロゴはゲーム側のシール `LOGO_POS`）
- **浮いた部品を作らない**。どの部品も何かにつながっている
- 光の色は機体の能力の色：

| 光 | 機体 |
|---|---|
| シアン | Bastion・Juggernaut だけ（バリア） |
| 赤橙 | Cerberus（オーバーロード） |
| 赤 | Dragoon（頭部熱線） |
| 青（電気） | Arc Chain（テスラ）だけ（2026-12-08 ユーザー希望） |
| アンバー（オレンジ系） | それ以外ぜんぶ（Vanguard・Strider・Phantom・Dragonfly・Legion・Quake・Slider・武器） |

---

## 3. はまりどころ

- `split-sheet.py`：翼の先などが真ん中をまたぐと隣の図に入る → `XT`／`XB`／`YM`
- `add-glow.py` の amber が少ししか光らない機体がある（Phantom で 0.03%）。式はゆるめてあるが、足りなければ gain を上げる
- ヘッドレスのブラウザは時間の進みが遅い。ポーズの途中を撮るときは `PRE` でポーズを直接入れる
- ロックされたボディ・ドライブは `ingame-shot.js` が自動で解除する（`UNL`）
- 脚のビルダーで `strH` のような共有の変数を使うと、次に組み立てる機体に残る → 高さは戻り値で返す
- 一時ファイルを `models/_*.json` に置いたら必ず消す
- ゲーム内の脚の間の黒い筒は街のボラード（機体の部品ではない）

---

## 4. 機体ごとのメモ（コードの入口）

| 機体 | モデル id | WIP フラグ | 定数・関数 |
|---|---|---|---|
| Vanguard v6 | `w_vang2` | `vang2Model` | `VG2`、`vang2Sculpt` |
| Strider v5 | `w_vlegs2` | `str2Model` | `SL2`、`str2Leg` |
| Phantom v4 | `w_phan2` | `phan2Model` | `PG2`、`phan2Sculpt`（背中のビーコン `bcn` が回る） |
| Dragonfly v2 | `w_dfly2` | `dfly2Model` | `DF2`、`dfly2Sculpt`、`dfTick`（4つのジェットが進む向きに傾く） |
| Cerberus v2 | `w_cerb2` | `cerb2Model` | `CG2`、`cerbSculpt`（背中の扉2枚） |
| Legion v6 | `w_legion2` | `leg2Model` | `LEG2`、`legSculpt`（サイロのふた） |
| Quake v1 | `w_qk2` | `qk2Model` | `qk2Leg` |
| Dragoon v14 | `w_drag2` | `drag2Model` | `DRG2`、`dragSculpt` |
| Slider v1 | `w_sl2` | `sl2Model` | `SLD`、脚ビルダーの `skate` の分岐 |
| Bastion v4 | `w_fort2` | `fort2Model` | `fortSculpt` |
| Tarantula v1 | `w_tar2` | `tar2Model` | `TR2`、`tar2Sculpt`（6本、3本ずつ交互）、`tarPose`（`lift` は脚ごとの userData）、`tar2Glow` |
| Juggernaut v5 | `w_jug2` | `jug2Model` | `jug2Sculpt` |
| Tempest v4／Squall v4 | `w_tem2`・`w_sq2` | `gun2Model` | `gun2Model()` |
| エイリアン3体 | `drone2`・`hound2`・`spider2` | `alien2` | `AID(k)`（新しいモデルがあればその id）。NORN QUEEN v2 は口（ビームの出る所）の高さ `MY` が .575→.402 |
| 作り直した武器11本 | `w_<t>2`（rkt・pod・tesla・cannon・burst・shot・flame・twin・msl・beam・melt） | `wp2Models` | `wpSculpt`（古いモデルと同じ置き方。動く部品：Arc Chain `ring` 回る・`coil` 撃つと青く光る、Breacher `fore` ポンプ、Behemoth `brl` 反動・`cyl` 回ってリロードで外へ振り出す、Hammerhead `eng` 揺れる、Seraph `rg0`〜`rg2` チャージで回る）。モデルは取り付け部が +x 側：s>0 の側では左右反転して付ける（Gemini は反転せず横に寝かせる）。Legion v2 のレール・Cerberus v2 の肩は機関銃を横倒しにするが、作り直した武器（`a.nw`）は立てたまま。Solar Lance はテスト版で名前が Seraph |

- 武器の `wp-frame.py` の設定（2026-12-08）：Arc Chain `{"parts":{"ring":{"box":[-0.2,-0.17,-0.2,0.2,0.2,-0.075],"o":[0,0.012,-0.15]},"coil":{"box":[-0.085,-0.07,-0.56,0.085,0.085,-0.21],"o":"c"}}}`、Breacher `{"parts":{"fore":{"box":[-0.13,-0.105,-0.61,0.13,-0.005,-0.4],"o":"c"}}}`、Behemoth `{"parts":{"brl":{"box":[-0.11,-0.07,-0.59,0.11,0.15,0.01],"o":"c"},"cyl":{"box":[-0.2,-0.08,-0.86,-0.07,0.12,-0.62],"o":"c","hg":[-0.07,-0.085,-0.74]}}}`、Hammerhead `{"parts":{"eng":{"box":[-0.25,-0.16,-1.01,0.25,0.3,-0.75],"o":"c"}}}`、Seraph はリング3つ `rg0`〜`rg2`（z -0.455／-0.345／-0.24、`r` 0.088／0.082／0.072 でレールを外す）、ほかは `{}`。発光：Arc Chain blue 1.4、Seraph cyan 1.4、Smelter red 1.6、Volley・Inferno・Swarm amber 1.6、ほかはなし。テクスチャは 1024px に縮めてから圧縮
- Slider の `split-wheel-legs.py` の設定：`{"hip":[0.75,-0.12],"knee":[0.05,0.0],"mid":[-0.41,-0.31],"ank":[-0.82,-0.11],"lx":0.475,"kw":[-0.11,0.3,0.18],"tw":[-0.87,-0.35,0.13],"wx":0.17,"pelX":0.3,"pelY":0.42,"pelTop":0.9,"footY":-0.8,"force":[["k",-0.1,0.21,0.19,0.6],["f",-0.8,-0.62,-0.6,-0.2]]}`

## 5. これまでの経緯（短く）

- 2026-12-06：最初は図形だけでデザインし、Gemini で三面図 → Tripo にしていた（Vanguard v5 など。資料は `docs/design/` に残っている）
- 2026-12-07：全部を GPT Image 2.5 で作り直す方針に変更。図形モデルは形の目安として必ず作り、GPT に清書させる
