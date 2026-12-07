# 作り直し・新規モデルの一覧（2026-12 Tripo Max プランの1か月で作る）

Tripo Max プラン（25000クレジット）の1か月で、まとめて作る。作ったモデルは `WIP` / `WIP_MODELS` でテスト版だけに出しておき、アップデートごとに少しずつ公開する。
作り方は `docs/design-rules.md` と `docs/design-workflow.md`（図形 → Gemini の 2x2 三面図 → Tripo の三面図から3D → 取り込み）。

**「まだやってないの教えて」と聞かれたら、残っているものを今のモデルの画像付きで見せる**（`docs/design/current/` の一覧画像や `tools/design/model.js` で撮った画像）。

**ボディを見直すときは、セットのドライブ（`docs/lore.md` の組み合わせ表）も一緒に見直す**：Vanguard／Strider、Legion／Quake、Dragoon／Slider、Bastion／Juggernaut、Lancelot／Chariot、Cerberus／Tarantula。つないだときに一体に見えるように。すでに図形が決まった Cerberus・Legion・Dragoon のドライブ（Tarantula・Quake・Slider）も、あとで同じように見直す

できたら `[x]` にする。`()` の中はゲームの中の id とモデルのファイル名。

---

## A. 本番に出ているものの作り直し（47）

### ボディ（8）
- [ ] Vanguard（`std`・`w_vang`）… v6（GPT `docs/design/gemini/vanguard_v6_gpt.webp`）を Tripo にした（`docs/design/tripo/vanguard_v6_hd.glb`、水色ライトはテクスチャでアンバーに塗り替え）→ `w_vang2` としてテスト版で差し替え中（`WIP.vang2Model`、位置は `VG2`）。公開するとき `w_vang` と置き換える
- [x] Phantom（`lite`・`w_phan`）… **今のモデルのまま使う**（戦闘機の機首・青いキャノピー・ハシゴの形がよいため）。図形 v3（`docs/design/phantom_v3_sheet.png`）は、作り直すことになったとき用に残す
- [ ] Cerberus（`cerb`・`w_cerb`）… 図形 v1 決定（猫背の胸・首3本の銃台・胸の目3つ・背中の両開き扉の奥に炉）。Gemini できた（`docs/design/gemini/cerberus_v1_sheet.jpg`、4枚に分割済み。横の図は左側から見た向き＝`cerberus_v1_left.png`）。Tripo でできた（`docs/design/tripo/cerberus_v1_hd.glb`）→ 背中の扉2枚を切り分けて `w_cerb2` としてテスト版で差し替え中（`WIP.cerb2Model`、`CG2`。モデルは中が空でないので、炉は背中の面に置き、扉が開いている間だけ見せる）
- [ ] Legion（`quad`・`w_legion`）… 図形 v5 決定（Vanguard を Valkyrja が改造：ポッドを外し、肩を0.8倍に小さく、胸の前を厚い大きな板2枚に、作業灯5つ、両肩の上に軽武器のレール、背中のサイロからタレット）。Gemini できた（`docs/design/gemini/legion_v5_sheet.jpg`、4枚に分割済み。横の図はサイロが見えず崩れているので、Tripo には正面・背中・斜めの3枚を使う）。Tripo 待ち。取り込むときサイロのふた2枚とタレットの柱は別部品
- [ ] Dragoon（`chim`・`w_drag`）… 図形 v13 決定（`docs/design/dragoon_v13_sheet.png`：箱型の胸と前のハッチ、太い腰、左寄りの白いドームの中に黒とオレンジのカメラ、右肩に乗った L 字レールに沿って背中の重武器が肩の上へ展開）。Gemini ではレールが崩れたので Hi3D の画像生成で作った（`docs/design/gemini/dragoon_v13_hi3d_sheet.png`、4枚に分割済み）。Tripo 待ち。取り込むときレール上の台車は別部品にし、展開をレールの道筋どおりに動かすコードを書く（今の `poseFold`/`poseDeploy` を置き換え）
- [ ] EBB-13 Bastion（`fort`・`w_fort`）… 図形 v3 決定（`docs/design/bastion_v3_sheet.png`：今の形を残し、胸の前を船首のように突き出して正面を分かりやすく、頭パーツなし。黒い八角形の輪は背中の襟で支え、背中は台形の黒い板。輪の中はゲームと同じ炉（コア・回るリング3本・玉6つ）。Helix のシアンの光る線）。Juggernaut（v2）とセット。Gemini 待ち。取り込むとき輪の中の炉はコードのまま（`fortRx`）
- [x] Lancelot（`lanc`・`w_lanc`）… **今のモデルのまま使う**（完成度が高い。`docs/design/lancelot_current_sheet.png`）
- [ ] Lancelot の盾（`w_lsh`）

### ドライブ（6）
- [ ] Strider（`bip`・`w_vlegs`）… v5（GPT `docs/design/gemini/strider_v5_gpt.webp`）を Tripo にした（`docs/design/tripo/strider_v5_hd.glb`）→ `tools/split-legs.py`（`.65 0 .12 .1 .55 .3 .3 .05`）で腰・太もも・すねに分けて `w_vlegs2` としてテスト版で差し替え中（`WIP.str2Model`、`SL2`）。今は羽を隠している
- [x] Dragonfly（`drone`・`w_dfly`）… **今のモデルのまま使う**（Phantom とセットで見た目がそろっている）
- [x] Tarantula（`spider`・`w_tar`）… **今のモデルのまま使う**（新しい Cerberus と色がそろっている）
- [ ] Quake（`rev`・`w_qk`）
- [ ] EBD-5 Juggernaut（`tank`・`w_jug`）… 図形 v5 決定（`docs/design/juggernaut_v5_sheet.png`：Bastion とセット。今の箱型の車体・上の回転台を残し、正面は顔に見えないよう横長の吸気口（奥がシアンに光り、縦のスリット）、脚は三角キャタピラ（駆動輪が後ろ寄りの頂点、前は長い坂）。外側に白い三角の板と光るハブ。後ろに横向きのガラスの筒（両はしに黒いふた・黒い帯2本）があり、中に Bastion の輪と同じ炉（光るコア・回るリング3本・玉6つ）。その上に黒いエンジンブロックと、後ろ向きの大きなジェットノズル2つ（中が光る。Tackle のブースター。今の排気筒の煙 `jugStk` はノズルから出すように変える））。取り込むとき筒の中の炉はコードで動かす（`fortRx` と同じ作り）。Gemini 待ち
- [ ] Chariot（`horse`・`w_hrs`）

### 武器（13）
- [ ] Tempest（`gat`・`tempest`）… 図形 v3 決定（大きなドラム1つから上下へ給弾）。Gemini できた（`docs/design/gemini/tempest_v3_sheet.jpg`、4枚に分割済み）。Tripo でできた（`docs/design/tripo/tempest_v3_hd.glb`。背中のふたに銃口のような穴が出たので、Squall の背中のふた（`w_sq2` の `cap`）を貼っている）→ `tools/split-gun.py` で本体・銃身2つ・ドラムに分けて `w_tem2` としてテスト版で差し替え中（`WIP.gun2Model`、`gun2Model()`）
- [ ] Squall（`mini`）… 今は Tempest の流用。専用モデルを作り、コードで貼っている箱のカバーをやめる。図形 v3 → Gemini できた（`docs/design/gemini/squall_v3_sheet.jpg`、Tripo 用に4枚に分割済み）。Tripo でできた（`docs/design/tripo/squall_v3_hd.glb`）→ `w_sq2` としてテスト版で差し替え中（Tempest と同じ `WIP.gun2Model`）
- [ ] Volley（`rkt`）・[ ] Trident（`pod`）・[ ] Arc Chain（`tesla`）
- [ ] Behemoth（`cannon`）・[ ] Hammerhead（`burst`）・[ ] Breacher（`shot`）・[ ] Inferno（`flame`）
- [ ] Gemini（`twin`）・[ ] Swarm（`msl`）
- [ ] Solar Lance（`beam`）・[ ] Smelter（`melt`）

### 雑魚（12）
- [ ] Surtling（`drone`）・[ ] Draugr（`bug`）・[ ] Garm（`hound`）・[ ] Huginn（`jelly`）
- [ ] Muspel（`mort`）・[ ] Ullr（`snip`）・[ ] Svalinn（`shld`）＋盾2枚（`shldS`・`shldN`）
- [ ] Skoll（`w_sko`）・[ ] Logi（`logi`）・[ ] Dvalin（`dval`）

### ボス（6）
- [ ] FENRIR（`fenrir`）・[ ] NORN QUEEN（`spider`）・[ ] JORMUNGANDR（`arma`）
- [ ] HRUNGNIR（`w_hru`）・[ ] NIDHOGG（`w_nid`）・[ ] SURTR（`w_sur`）

---

## B. 次のアップデート用（テスト版にある作りかけ・28）

### ボディ（5）
- [ ] Raptor（`rapt`）・[ ] Ironside（`turr`）・[ ] Gawain（`kngt`）
- [ ] Shepherd（`shep`）＋背中から出す攻撃ドローン（Flock）

### ドライブ（3）
- [ ] Rex（`rex`）・[ ] Rumble（`roll`）・[ ] Slider（`skate`）

### 武器（6）
- [ ] Longinus（`harpoon`）・[ ] Gauss（`gauss`）・[ ] Ion（`ion`）・[ ] Nova（`nova`）・[ ] Talon（`dbl`）
- [ ] Chainsaw（`csaw`。Gawain の左腕に固定）

### FROST HARBOR の敵（7）
- [ ] Rán（`w_ran`）・[ ] Kólga（`w_kol`）・[ ] Drífa（`w_dri`）・[ ] Mjöll（`w_mjo`）
- [ ] AEGIR（`w_aeg`）・[ ] BALDR（`w_bal`）・[ ] NAGLFAR（`w_nag`）

### 予備（7）
作り直しで失敗したもの・急に必要になったもののための枠

---

## C. マップの小物（29＋新規）

画面に大きく映る建物・ランドマークは丁寧に、小さく何個も置く物（ドラム缶など）は2回くらいで決める。
**砂漠の「埋もれたロボの残骸」は、機体を作り直した後に、新しい Vanguard などの形に合わせて作る。**

### DEAD CITY（14）
- [ ] 廃ビル3種（`w_bd1`・`w_bd2`・`w_bd3`）
- [ ] 折れた巨大タワー（`w_tower`）・[ ] 崩れた建物の一角（`w_cnr`）
- [ ] 焼けた乗用車（`w_car`）・[ ] 横転バス（`w_bus`）・[ ] 瓦礫の山（`w_rub`）
- [ ] 信号機（`w_tlt`）・[ ] 街灯（`w_lamp`）・[ ] 給水塔（`w_wtw`）・[ ] バリケード（`w_bar`）
- [ ] ガスタンク（`w_gas`）・[ ] `w_ms`（何の小物か要確認）

### SCORCHED DUNES（10）
- [ ] 岩（`w_drk`）・[ ] 縦長のメサ（`w_dmp`）・[ ] 台形のメサ（`w_dmt`）
- [ ] 埋もれたロボの残骸：頭・腕・胴体・脚（`w_dbh`・`w_dba`・`w_dbt`・`w_dbf`）
- [ ] 肋骨の化石（`w_drib`）・[ ] トラックの残骸（`w_dtrk`）・[ ] ドラム缶（`w_ddrm`）

### FROST HARBOR（5）
- [ ] ガントリークレーン（`w_hcrn`）・[ ] 倉庫（`w_hwh`）・[ ] コンテナ（`w_hcon`）
- [ ] 氷塊・流氷（`w_hice`）・[ ] フォークリフト（`w_hfk`）

### 新しく足す候補（`docs/ideas.md` より）
- [ ] 砂漠：墜落した宇宙船（ランドマーク）・テント・給油所・溶岩アリーナの玄武岩の柱と噴気孔
- [ ] 港：係船柱・雪をかぶったドラム缶・氷山

---

## D. まだ形が決まっていないもの（作れるのは設定が決まってから）

- マップ4 キャニオン（採掘場の跡地）のボス（2〜3体が同時に出る）と小物
- マップ5 化学プラントのボス ORIGIN

---

## 作る回数の見込み

| | 数 | 1つあたりの回数 | 回数 |
|---|---|---|---|
| A 作り直し | 47 | 3 | 約140 |
| B 次のアップデート | 28 | 3 | 約85 |
| C 小物 | 約35 | 2 | 約70 |
| 合計 | 約110 | | **約300回** |

Max の 25000クレジットだと、1回あたり約80クレジットまで使える。最初の Vanguard で実際に1回何クレジットかかったかを見て、ここを直す。

**2026-12-07：実際に買ったのは Pro（2000クレジット・1か月）。** 上の約300回は作れないので、初期機体（Vanguard・Strider・Tempest・Squall）→ 図形まで決まったボディ・ドライブ（Cerberus・Legion・Dragoon・Bastion・Juggernaut）の順に作り、それ以外は今のモデルを使う。最初の1体で、画像生成と3D化が1回何クレジットかを記録して、残りの予定を決め直す。
- 三面図から3D（H3.5 プレビュー版・テクスチャ 2K・ライティング除去オン・ポリゴン 20000・パーツ分けとウルトラメッシュと PBR はオフ）：**1回 40クレジット** → 2000で約50回。「パーツごとに生成」のお試し1回は Dragoon（レールと台車を分ける）に取っておく

## 公開の順番（案）

1. 初期機体（Vanguard・Strider・Tempest・Squall）
2. ほかのボディ・ドライブ・武器（メーカーごと）
3. 雑魚とボス（マップごと）
4. マップの小物（マップごと）
5. B の作りかけを、それぞれの新パーツとして公開するときに
