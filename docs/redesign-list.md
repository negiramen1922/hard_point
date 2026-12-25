# 作り直し・新規モデルのチェックリスト（進み具合の共有用）

**手順は `docs/design-workflow.md`。** 1体進むたびにこの表を直して commit する（別のチャットでもここを見れば続きが分かる）。
最終更新：2026-12-07（BUILD 292）

**「まだやってないの教えて」と聞かれたら、残っているものを今のモデルの画像付きで見せる**（`docs/design/current/` の一覧画像や `tools/design/model.js` で撮った画像）。
**ボディはセットのドライブと一緒に見直す**（`docs/lore.md` の組み合わせ表）。

記号：✅ できた　🔶 作業中・ユーザー待ち　⬜ まだ　— いらない
列：**図形**＝図形モデル（`gpt_inputs/<名前>_blockout.png`）→ **GPT**＝GPT の三面図（`docs/design/gemini/`）→ **3D**＝Tripo の GLB（`docs/design/tripo/`）→ **テスト版**＝`WIP` のフラグでテスト版に出した → **公開**＝本番に出した

---

## A. 本番に出ているものの作り直し

### ボディ（7）とドライブ（6）— セットごとに並べる
| セット | パーツ | 図形 | GPT | 3D | テスト版 | 公開 | 今の版・メモ |
|---|---|---|---|---|---|---|---|
| ATLAS 初期機体 | Vanguard（`std`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v6（`w_vang2`）。水色のライトはアンバーに塗り替え。もっと汚した版の GPT プロンプトは用意済み（使うかはユーザー次第） |
| | Strider（`bip`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v5（`w_vlegs2`）。歩く姿はまだ見ていない |
| ATLAS 軽量 | Phantom（`lite`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v4（`w_phan2`）。背中のジャッジメント用ビーコンが回る、横向きのハシゴ |
| | Dragonfly（`drone`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2（`w_dfly2`）。プロペラ → 4隅のジェット。3Dはジェットの前後の間が GPT の絵より狭い（ユーザーが気にしている）。動きはまだ見ていない |
| ATLAS 重量 | Cerberus（`cerb`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2（`w_cerb2`）。背中の扉2枚がオーバーロードで開く、赤橙の光 |
| | Tarantula（`spider`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v1。5本→6本に戻す。膝を胴より高く、前にアンバーのライト5つ・後ろにエンジンと排気、太ももの下に油圧シリンダー、尖った脚先は鋼の筒から伸びる杭（Anchor で伸びる）、Anchor 中だけ脚の付け根の輪が光る。図形モデルは shapes.html の `α`（歩き）・`β`（Anchor）・`γ`（Cerberus と）。GPT は3枚から選んだ `tarantula_v1_gpt.webp`。`w_tar2`（`tar2Model`、`TR2`・`tar2Sculpt`）。`tools/split-spider.py` で胴＋脚6本のもも・すねに分けた。Anchor の太ももの持ち上げは 0.8→0.3（膝が高いので）。光は Anchor で強くなる（`tar2Glow`）。歩く姿はまだ見ていない |
| Valkyrja | Legion（`quad`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v6（`w_legion2`）。サイロのふたが開く、腕の先に軽武器 |
| | Quake（`rev`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v1（`w_qk2`）。逆関節、腰のノズルからジャンプの噴射 |
| 東方重工 | Dragoon（`chim`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v14（`w_drag2`）。右肩のポッドのレール、赤い光 |
| | Slider（`skate`・B から前倒し） | ✅ | ✅ | ✅ | ✅ | ⬜ | v1（`w_sl2`）。骨ごとに分けて膝とかかとの車輪が回る。歩き→ひざまずきの動きはまだ見ていない |
| Helix | Bastion（`fort`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v4（`w_fort2`）。輪の中の炉はコードで回す、シアンの光 |
| | Juggernaut（`tank`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v5（`w_jug2`）。130%、キャタピラが回る、タックルでバリア |
| Knight Rounds | Lancelot（`lanc`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2。大兜（T字ののぞき穴・オレンジのとさか）、稜線の胸当て、重ね板の肩当て、草摺。右腕に武器レール・右肩に武器台、左は前腕なしの L字の盾アーム（縦の蝶番で盾が開閉するだけ）。図形は shapes.html の `δ`（`κ`・`λ` は Strider に載せた姿）。GPT は3枚から選んだ `lancelot_v2_gpt.webp`（L字の腕が真ん中をまたぐので `XT=628 XB=565 YM=510` で切った）。Tripo `lancelot_v2_hd.glb` → `w_lanc2`（WIP `lanc2Model`、`LG2` で位置合わせ）。テスト版で確認待ち |
| | （あとで）Lancelot v3 | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | 盾が脇から胸の正面へ回り込む今の動きに合わせて、左腕・肩まわりを作り直したほうがよさそう（ユーザーの意見、2026-12-07） |
| | Lancelot の盾（`w_lsh`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2。縦長のカイトシールド（Strider に載せると膝のあたりまで）、ふちの内側のアンバーの線が Bulwark で光る。図形 `ε`・`ι`（光る）。GPT は `lancelot_shield_v2_gpt.webp`。Tripo → `w_lsh2`。蝶番の先で開閉するだけだと体を守れないので、構えると脇から胸の正面へ回り込む動き（`poseShield` の `h2`）。テスト版で確認待ち |
| | Chariot（`horse`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2。頭と首なし（胸の装甲板）、今のモデルと同じ2段の脚と広がったひづめ、お尻の噴射口（Gallop）、節のしっぽ。図形 `ζ`・`θ`（Gallop）、`η` は Lancelot を載せた姿。GPT は3枚から選んだ `chariot_v2_gpt.webp`（`XT=440 XB=440 YM=497` で切った）。Tripo `chariot_v2_hd.glb` → `w_char2`（WIP `char2Model`、`CH2`）。脚は `split-horse.py` で太もも・すねに分けた。テスト版で確認待ち |

### 武器（14）

Tripo は **10k ポリゴン・2k テクスチャ**で作る（`glb2model.py <glb> <json> 2048`）。形を見直すかどうかは 2026-12-07 に決めた：そのまま作り直し＝Behemoth・Hammerhead・Gemini・Trident、Inferno はおおむねそのまま、少し見直し＝Breacher・Volley・Swarm、形から考え直し＝Solar Lance・Smelter・Arc Chain

| 武器 | 図形 | GPT | 3D | テスト版 | 公開 | メモ |
|---|---|---|---|---|---|---|
| Tempest（`gat`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v4（`w_tem2`）。本体・銃身2つ・ドラムに分けた |
| Squall（`mini`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v4（`w_sq2`）。初めての専用モデル。Legion のタレットにも使う |
| Volley（`rkt`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v3：今の見た目のまま前面3×3（ロケット8＋中央に照準レンズ）。`volley_v3_*`。GLB 受け取り済み（`volley_v3_hd.glb`）、テスト版に組み込み済み（`w_rkt2`、WIP `wp2Models`、2026-12-08） |
| Trident（`pod`） | ✅ | ✅ | ✅ | ✅ | ⬜ | 図形 `φ`（今の形をなぞった：7連のポッド3つを三角に。ポッドはクリーム、後ろは穴の抜けた暗い面で前と同じ 2-3-2 の並び）。v1・v2 は背面の穴が合わず、図形からやり直した `trident_v3_gpt.webp` に決定（そのまま切れた）。Tripo 待ち。Tripo `trident_v3_hd.glb` 受け取り済み、テスト版に組み込み済み（`w_pod2`、WIP `wp2Models`、2026-12-08） |
| Arc Chain（`tesla`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v5：**案B テスラコイル型に決定**（2026-12-08）。後ろ＝交換式バッテリー缶、本体＝変圧器の箱＋青ランプの充電ゲージ＋下の両側にコンデンサ缶、中央＝碍子＋銅線を巻いた太いコイル、先端＝大きなドーナツ形の放電リング（回す）＋青い放電点3つ＋中央の棒の先に青い球。光は青（武器のアンバーの例外）。**撃つときにコイルを青く光らせる**（組み込みでコイルを別パーツにして発光を上げる）。案C は `arc_chain_C_blockout.png`／`mkArcFork` に残した。`arc_chain_v5_*`（`XT=420` で切った）。GLB 受け取り済み（`tripo/arc_chain_v5_hd.glb`）、テスト版に組み込み済み（`w_tesla2`、WIP `wp2Models`、2026-12-08） |
| Behemoth（`cannon`） | ✅ | ✅ | ✅ | ✅ | ⬜ | 図形 `σ`（今の形をなぞった）。GPT は `behemoth_v1_gpt.webp`（`XT=400 XB=400 YM=500` で切った）。斜めの図はシリンダーが銃身の下にずれているので Tripo には正面・右・背面の3枚だけ。Tripo `behemoth_v1_hd.glb`（10k・2K）受け取り済み、テスト版に組み込み済み（`w_cannon2`、WIP `wp2Models`、2026-12-08） |
| Hammerhead（`burst`） | ✅ | ✅ | ✅ | ✅ | ⬜ | 図形 `τ`（今の形をなぞった：三角に並んだ銃身3本、後ろにVツインのエンジン、下に弾薬箱。薬莢が飛び出すのはなし）。GPT は `hammerhead_v1_gpt.webp`（1回目 `_pre` から薬莢を消す編集。`XT=420 XB=440 YM=500` で切った）。Tripo `hammerhead_v1_hd.glb`（10k・2K）受け取り済み、テスト版に組み込み済み（`w_burst2`、WIP `wp2Models`、2026-12-08） |
| Breacher（`shot`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v2：ちゃんとしたポンプ式に（外の予備弾なし、排莢口、油圧ラム）。`breacher_v2_*`。GLB 受け取り済み（`breacher_v2_hd.glb`）、テスト版に組み込み済み（`w_shot2`、WIP `wp2Models`、2026-12-08） |
| Inferno（`flame`） | ✅ | ✅ | ✅ | ✅ | ⬜ | 図形 `χ`。少し見直し（ユーザーの希望）：燃料タンクは外側に2本だけ、長いホースがたるんでノズルの2つ目の輪につながる。先端は細くすぼまり、下の点火パイプが先で上に曲がって種火が口の前に来る。GPT は `inferno_v1_gpt.webp`（`XT=400` で切った）。斜めの図はホースが反対側に回っているので Tripo には正面・右・背面の3枚だけ。Tripo `inferno_v1_hd.glb` 受け取り済み、テスト版に組み込み済み（`w_flame2`、WIP `wp2Models`、2026-12-08） |
| Gemini（`twin`） | ✅ | ✅ | ✅ | ✅ | ⬜ | 図形 `υ`（今の形をなぞった：2本の段付き銃身、上に V に傾いたドラム2つ）。GPT は `gemini_v1_gpt.webp`（`XT=480 XB=500 YM=520` で切った）。正面の図は銃身が手前下に伸びて見える。Tripo `gemini_v1_hd.glb`（10k・2K）受け取り済み、テスト版に組み込み済み（`w_twin2`、WIP `wp2Models`、2026-12-08） |
| Swarm（`msl`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v4：**扉なし**で作り直し（2026-12-08）。扉付きの v2/v3 は Tripo で箱が薄っぺらくなった（AIは消して直すのが苦手なので、ブロックアウトから作り直す）。扉がほしければゲーム側で別パーツにして撃つときだけ開く。`swarm_blockout.png`→`swarm_v4_*`。GLB 受け取り済み（`tripo/swarm_v4_hd.glb`）、テスト版に組み込み済み（`w_msl2`、WIP `wp2Models`、2026-12-08） |
| Solar Lance（`beam`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v3：Helix 風（白い卵形の殻＋開いた槍＋八角形リング3つ、シアン）。`solar_lance_v3_*`。GLB 受け取り済み（`tripo/seraph_v3_hd.glb`）、テスト版に組み込み済み（`w_beam2`、WIP `wp2Models`、2026-12-08）。名前は **Seraph** に変える（2026-12-08 決定。組み込むときに直す）。あとで作る軽武器のビームは **Halo**（八角形のリング1つ＋短い放射部） |
| Smelter（`melt`） | ✅ | ✅ | ✅ | ✅ | ⬜ | v6：箱（炉）＋四角錐ノズル、白はやめる。のぞき窓は熱で光らせる。`smelter_v6_*`（`XB=420` で切った）。GLB 受け取り済み（`tripo/smelter_v6_hd.glb`）、テスト版に組み込み済み（`w_melt2`、WIP `wp2Models`、2026-12-08） |

### 雑魚（12）・ボス（6）— まだ手を付けていない
- [x] Surtling（`drone`）※元絵 `surtling_concept.webp` を三面図なしで Tripo（`tripo/surtling_lava_hd.glb`）。テスト版に組み込み済み（`drone2`、WIP `alien2`、2026-12-08）・[ ] Draugr（`bug`）・[x] Garm（`hound`）※元絵 `garm_concept.webp` から Tripo（`tripo/garm_v3_hd.glb`）。テスト版に組み込み済み（`hound2`、WIP `alien2`、2026-12-08）・[ ] Huginn（`jelly`）
- [ ] Muspel（`mort`）・[ ] Ullr（`snip`）・[ ] Svalinn（`shld`）＋盾2枚（`shldS`・`shldN`）
- [ ] Skoll（`w_sko`）・[ ] Logi（`logi`）・[ ] Dvalin（`dval`）
- [ ] FENRIR（`fenrir`）・[x] NORN QUEEN（`spider`）※ユーザーが1万ポリゴンで作り直した（`tripo/norn_queen_v2_hd.glb`）。テスト版に組み込み済み（`spider2`、WIP `alien2`、2026-12-08）・[ ] JORMUNGANDR（`arma`）
- [ ] HRUNGNIR（`w_hru`）・[ ] NIDHOGG（`w_nid`）・[ ] SURTR（`w_sur`）

---

## B. 次のアップデート用（テスト版にある作りかけ）

- ボディ：🔶 Raptor（`rapt`）：図形 ✅（`gpt_inputs/raptor_blockout.png`、Rex に載せた形 `raptor_rex_blockout.png`。`shapes.html` の `mkRaptor`）→ プロンプト ✅ → GPT ✅（`gemini/raptor_v1_gpt.webp`、切り分け済み `raptor_v1_{front,right,back,q}.png`。XT=340 XB=400 YM=510）→ Tripo ✅（`tripo/raptor_v1_hd.glb`）→ テスト版 ✅（`w_rapt2`、WIP `rapt2Model`、`raptSculpt`。尻尾は `tail` パーツで揺れる。目は赤、他のライトはアンバー）・[ ] Ironside（`turr`）・[ ] Gawain（`kngt`）・[ ] Shepherd（`shep`）＋攻撃ドローン（Flock）
- ドライブ：🔶 Rex（`rex`）：図形 ✅（`gpt_inputs/rex_blockout.png`、かがんだ形 `rex_prowl_blockout.png`。`mkRex`）→ プロンプト ✅ → GPT ✅（`gemini/rex_v1_gpt.webp`、切り分け済み `rex_v1_*`）→ Tripo ✅（`tripo/rex_v1_hd.glb`、足首の後ろのとげはユーザーの指示で消した）→ テスト版 ✅（`w_rex2`、WIP `rex2Model`、`rex2Leg`。split-rev `{"hip":[0.4,0.45],"knee":[-0.15,-0.55],"hock":[-0.8,0.0],"ank":[-0.92,0.85],"lx":0.55,"pelO":9,"pelY":9,"pelX":0.36,"pelYc":0.45,"footY":-0.74}`）・[ ] Rumble（`roll`）（Slider は A の表へ）・🔶 Gyro（`uni`）：玉はほぼ今のまま、カバーを作り直す（ユーザー 2026-12-16）。図形 ✅（`gpt_inputs/gyro_blockout.png`、`mkGyro(0)`、キー Ϩ。3案から A＝前から後ろへ重ねた装甲板3枚・左右の小さな張り出し・上の箱に水色のランプ）→ プロンプト ✅（付けるのは図形1枚だけ）→ GPT ✅（`gemini/gyro_v1_gpt.webp`、切り分け済み `gyro_v1_*`。XT=520 XB=530 YM=505）→ Tripo ✅（`tripo/gyro_v1_hd.glb`、19,050 を 10,000 に）→ テスト版 ✅（`w_gyro2`、WIP `gyro2Model`。cyan 1.2。玉とカバーを分けた：玉は球面上の下半分＋上下反転した写し（上半分はカバーの下で欠けていた）。`GY2.s=1.75`）
- 武器：[ ] Longinus（`harpoon`）・🔶 Gauss（`gauss`）：図形 ✅（`gpt_inputs/gauss_blockout.png`、閉じた形 `gauss_closed.png`。`mkGauss`、キー Κ/Μ。今の形をなぞり、ユーザーが選んだ所だけ変更：レールの支え2か所・先を斜めに切って内側をとがらせる・本体の箱を大きく・箱の側面の上寄りに光る線1本。色はグレーのまま）→ プロンプト ✅ → v1 の GPT は図形とほぼ同じ絵になったので、図形からやり直し（v2：`gauss_v2_blockout.png`、`mkGauss2`、キー Ϟ/Ϡ。コンデンサ片側2本・ケーブル・支え3つ、レールを長く細く、レールのコイルなし）→ プロンプト v2 ✅（付けるのは図形1枚だけ）→ GPT ✅（`gemini/gauss_v2_gpt.webp`、切り分け済み `gauss_v2_*`。XT=270 XB=300 YM=500）→ Tripo ✅（`tripo/gauss_v2_hd.glb`、18,012 を `decimate-model.py` で 10,000 に）→ テスト版 ✅（`w_gauss2`、WIP `gauss2Model`。cyan 1.2。パーツ分けなし。チャージの光 `a.gslit` をレールのすき間に置き直す）・🔶 Zeus（`zeus`）：今の形をなぞった図形（`zeus_blockout.png`、`mkZeus`）はやめ、「電気の単発大砲」として作り直し（ユーザー 2026-12-16）。図形 ✅（`gpt_inputs/zeus_v5_blockout.png`、`mkZeus3`、キー Ϥ。白い角丸の砲尾・左右斜めの短い棒＋放電球・光る芯を3本のレールで囲む砲身・加速リング3つ・3本の爪の電極。途中の v2〜v4 は `zeus_v2〜v4_blockout.png`）→ プロンプト ✅（付けるのは図形1枚だけ）→ GPT ✅（`gemini/zeus_v1_gpt.webp`、切り分け済み `zeus_v1_*`。XT=345 XB=390 YM=505）→ Tripo ✅（`tripo/zeus_v1_hd.glb`、18,060 を 10,000 に）→ テスト版 ✅（`w_zeus2`、WIP `zeus2Model`。blue 1.2。パーツ分けなし）・🔶 Ion（`ion`）：図形 ✅（`gpt_inputs/ion_blockout.png`。`mkIon`。3点バーストが形でわかるよう、上にセル3本。リングをやめて、1発ごとに1段縮む3段の衝撃緩和の銃身＋左右のダンパー。縮んだ形 `ion_recoil.png`）→ プロンプト ✅ → GPT ✅（`gemini/ion_v1_gpt.webp`、切り分け済み `ion_v1_*`。XT=310 XB=310 YM=470）→ Tripo ✅（`tripo/ion_v1_hd.glb`、2万で作ったので 0.52 倍＝9,899。パーツ分けは `tripo/ion_v1_parts.json`）→ テスト版 ✅（`w_ion2`、WIP `ion2Model`。blue 1.2）・🔶 Nova（`nova`）：図形 ✅（`gpt_inputs/nova_blockout.png`。`mkNova`）→ プロンプト ✅ → GPT ✅（`gemini/nova_v1_gpt.webp`、切り分け済み `nova_v1_*`。XT=320 XB=330 YM=492）→ Tripo ✅（`tripo/nova_v1_hd.glb`、2万で作ったので 0.52 倍＝10,077。パーツ分けは `tripo/nova_v1_parts.json`）→ テスト版 ✅（`w_nova2`、WIP `nova2Model`。blue 1.2）・🔶 Talon（`dbl`）：図形 ✅（`gpt_inputs/talon_blockout.png`、中折れ `talon_open_blockout.png`。`mkTalon`）→ プロンプト ✅ → GPT ✅（`gemini/talon_v1_gpt.webp`、切り分け済み `talon_v1_*`。XT=315 XB=330 YM=450）→ Tripo ✅（`tripo/talon_v1_hd.glb`、2万で作ったので `decimate-model.py` で 0.54 倍＝10,008）→ テスト版 ✅（`w_dbl2`、WIP `dbl2Model`。wp-frame `{"parts":{"brk":{"box":[-0.4,-0.16,-0.555,0.4,0.12,0.01],"o":[0,-0.065,-0.54]}}}`、amber 1.4）・[ ] Chainsaw（`csaw`）・🔶 Crescendo（`cres`）：図形 ✅（`gpt_inputs/cres_blockout.png`、`mkCres`、キー Ϧ。ユーザーの指示で今の形のまま、細部だけ足す：ねじ・継ぎ目・銃口の溝・照準器のレンズ・上のリブ・排莢口）→ プロンプト ✅ → GPT v1 は図形そのまま（ユーザー「もとのまますぎる」）→ 図形 v2 ✅（`cres_v2_blockout.png`。トリガーなし・片側だけに長い溝と大きなオレンジのT字コッキングレバー・マガジンは見せない（上の透明マガジンも、一度足したストックの下の箱形もユーザーの指示でなし）・上面にリブのレール・照準器の横に赤いレーザーの発射口。短い赤いレーザーの線はゲームの中で出す・下半分の穴（親指の穴）と浮いて見えた部品をなくして1つの塊に）→ GPT ✅（`gemini/cres_v1_gpt.webp`、図形にかなり近いがユーザーが了承。切り分け済み `cres_v1_*`。XT=310 XB=360 YM=480）→ Tripo ✅（`tripo/cres_v2_hd.glb`、7,774 三角形。v1 の GLB はユーザーが作り直した）→ テスト版 ✅（`w_cres2`、WIP `cres2Model`。amber 1.2。パーツ分けなし。照準器の左のレンズ（モデル座標 -.049,.162,-.2）から短い赤いレーザー `a.lz`）
- FROST HARBOR の敵：[ ] Rán（`w_ran`）・[ ] Kólga（`w_kol`）・[ ] Drífa（`w_dri`）・[ ] Mjöll（`w_mjo`）・[ ] AEGIR（`w_aeg`）・[ ] BALDR（`w_bal`）・[ ] NAGLFAR（`w_nag`）
- 立ち絵（新規・2026-12-16）：[ ] 補給ポッド・[ ] 回復ドローン
- 小物（2026-12-18）：🔶 修復ドローン（`repairDrone`・`swarmInit`）：今の形 `Б` → 案1（輪で囲ったダクト・腹の緑の十字・修理アーム2本）図形 `Ӄ` → GPT ✅（`gemini/repdrone_v1_gpt.webp`、切り分け済み `repdrone_v1_*`）→ Tripo ✅（`tripo/repdrone_v1_hd.glb`、3,000 に減らした）→ テスト版 ✅（`w_rpd`、WIP `props2Model`）・🔶 補給ポッド（`supplyDrop`）：今の形 `Д` → 案1（脚付きの筒 `Ӆ`/`Ӈ`）は脱出ポッドに見えるのでやめ、「上から装備を落とすポッド」の案A 箱形に（`mkSupA`、`Ӎ`＝閉じ／`Ӑ`＝4面の壁が花びらのように開いた形、`suppod_blockout.png`）→ プロンプト ✅（E-4） → GPT ✅（`gemini/suppod_v1_gpt.webp`、切り分け済み `suppod_v1_*`）→ Tripo ✅（`tripo/suppod_v1_hd.glb`、4,000）→ テスト版 ✅（`w_sup`、WIP `props2Model`。壁が開く動きはまだ）。開いた版：プロンプト E-4b → GPT ✅（`gemini/suppod_open_v1_gpt.webp`、切り分け済み `suppod_open_v1_*`）→ Tripo ✅（`tripo/suppod_open_v1_hd.glb`、4,500）→ テスト版 ✅（`w_supo`）→ 閉じた形の扉を切って開いた形の板と合わせ、近づくと扉が開く動き ✅（`tools/door-swap.py`）・🔶 移送ポッド（`betaPod`）：今の形 `Ӂ` → 案1（コアを受け取る機械・上の6枚のふたが開いて中が水色）図形 `Ӊ`／開いた形 `Ӌ` → GPT ✅（`gemini/xferpod_v1_gpt.webp`、切り分け済み `xferpod_v1_*`）→ Tripo ✅（`tripo/xferpod_v1_hd.glb`、5,000）→ テスト版 ✅（`w_xfp`、WIP `props2Model`。ふたが開く動きはまだ）。図形 ✅ → プロンプト ✅（`prompts.md` E-3〜E-5）→ GPT 待ち
- 降下ポッド：✅ 案A（作り直した母艦の中に入れ、腹のハッチだけ見せる。BUILD 654、`podOff`）
- 新しいオオモノ（爆弾をふくらませる敵・2026-12-16）：ダンゴムシ型 v1（`mkBombBug`、キー ϓ・ϔ）は気持ち悪いので不採用 → 甲虫型 v2（`mkBombBug2`、キー ϕ＝頭を上げて爆弾・Ϗ＝頭を下げてためている所）は違う → 背中に爆弾の v3（`mkBombBug3`、キー Ϙ＝羽の殻を開いて背中で爆弾・ϙ＝閉じた所）→ 甲虫は使わないことに（ユーザー：迫撃虫をもとにしたい。図形 `oo_muspel_blockout.png`／キー Ϛ は残す）→ **大型Muspel v2**：今の迫撃虫をもとに、発射口を太く短くして、そこから爆弾がふくらむ（ユーザー案）＋頭を追加。図形 ✅（`gpt_inputs/oo_mortar_blockout.png`、`mkMortBig`、キー Ϝ＝爆弾なし・ϟ＝ふくらみ途中・ϝ＝ふくらみきり）→ プロンプト ✅ → GPT v1 は図形そのままでアレンジなし（`gemini/oo_mortar_v1_gpt.webp`、不採用）→ プロンプト v2b ✅（図形は目安だけ・部品ごとに作り込みを指定）→ v2c ✅（ユーザー：画像なし・文だけで）→ GPT v2 はアレンジは出たがグロい（`gemini/oo_mortar_v2_gpt.webp`）→ v2d ✅（つるっとした大きな殻・袋の中は透明な液だけ・目2つ）→ GPT v3 はよいが少しメカっぽい（`gemini/oo_mortar_v3_gpt.webp`）→ v2e ✅（機械の部品なし・筒も生き物の形）→ GPT ✅（`gemini/oo_mortar_v4_gpt.webp`、ユーザー「かなりいい」。切り分け済み `oo_mortar_v4_*`、切れ目はそのまま）→ Tripo ✅（`tripo/oo_mortar_v4_hd.glb`、9,894 三角形）→ テスト版 ✅（`models/oomort.json`、768px、光は `lime`。WIP `oomono`）（ゲームの動きは BUILD 572 でテスト版に。爆弾は発射口の上に出す）
- オオモノはそれぞれふつうの敵と別の見た目にする（2026-12-16 ユーザー）：[x] 大型Svalinn（`ooshld`） [x] 大型Ullr（`ooullr`） [x] 大型Huginn（クラゲ・閉じ `oojel`／開き `oojelo`）[x] 大型ムカデ（`oocenti`） [x] 大型イワハキ（岩を吐く甲虫・閉じ `oorock`／開き `oorocko`） [x] 大型殻虫（`ooshell`、GPT v3 `gemini/oo_shellbug_v3_gpt.webp` から Tripo、くちばしは出なかった。2026-12-17 ゲームに入れた）[x] 大型ケラ（`oomole`、GPT v1 の2枚目 `gemini/oo_molecricket_v1_gpt.webp` から Tripo、2026-12-17 ゲームに入れた）
- 新ボス WIDOW（2026-12-25・図形モデルの段階）：3案を見せた（`gpt_inputs/widow_options.png`、`shapes.html` の `mkWidow(v,op)`。A＝いまの仮モデル、B＝黒い蓮、C＝装甲のつぼみ。キー 閉じ あ・う・お／開き い・え・か／開きを後ろから き・く・け）。ユーザーが B＋装甲感 → B2（`mkWidow(3,op)`、キー さ・し・す、`gpt_inputs/widow_blockout.png`・`widow_b2_views.png`）。プロンプト「WIDOW v1」（閉じた全身・画像なし、文だけ）を渡した。GPT の絵 `gemini/widow_v1_gpt.webp`（脚6本、つぼみが斜め上に立ち、花びらは2段重ね）を受け取り、これを元に部品3つ（体・脚／花びら1枚／青いお尻＋砲）に分ける。その前に、砲身がお尻（つぼみ）から前へ伸びる形に直す「WIDOW v2」の編集プロンプトを渡した（ユーザーの希望）。→ `gemini/widow_v2_gpt.webp` に決定（ユーザー「かなりいい」）。部品3つのプロンプト（WIDOW v2 の部品3つ）を渡した。青いお尻＋砲 `widow_core_v1`・花びら `widow_petal_v1` は決定・切り分け済み（横の図は左向き＝Tripo の Left）、Tripo 待ち。体は `widow_body_v1` がつぼみの残り＋脚が増えて不採用 → つぼみを消した `gpt_inputs/widow_body_cut.png` を付ける描き直しプロンプトを渡した。→ `widow_body_v2` に決定・切り分け済み（斜めの図は奥の脚が隠れて切れ端が見えるので、Tripo は正面・左・背面の3枚だけ）。部品3つとも GLB が届き（`tripo/widow_{body_v2,core_v1,petal_v1}_hd.glb`）、`tools/widow-model.py` で変換してゲームに組み込み済み（`makeWidowSculpt`、`WIP.widow` でテスト版だけ）。ユーザーの確認待ち。花びらは1枚を複製し、内側6枚（大）＋外側6枚（小）で並べる予定。つぼみの軸は斜め上（今の仮モデルは水平）にする。花びらが開き腹がふくらむので、Tripo は ①体と脚と大砲 ②花びら1枚（ゲームで6枚に並べる） ③青い腹 の3つに分ける予定
- 新ボス HELIX（仮名・2026-12-25・案の段階）：廃ビルを背負う巨大カタツムリ。GPT の3案プロンプト（文だけ）→ 絵が来た（`gemini/helix_options_v1_gpt.webp`）。おすすめ＝B の体＋A の頭＋C の指で、体だけの絵が来た（`gemini/helix_body_v1_gpt.webp`）→ 弱点は背中のコアに決定。体 v2（背中にくぼみ・袋を暗く）とコアのプロンプトを用意、先に動きを試作（ユーザー 2026-12-25、BUILD 845、仮名 TENANT、`makeSnail`）→ 遊んで形を決めてから絵へ。動きは `docs/boss-moves.md` 2c
- 大きいバクダンムシ2種とハイブ（2026-12-23）：JUGGERNAUT とハイブは図形モデルが決まり（MEGATON v3 は見せた段階）、プロンプトを `prompts.md` に用意（一覧 `gpt_inputs/hive_bugs_overview.png`）。[ ] MEGATON（`brokkr`。v1 `mkMegaton` キー Ա → v2 `mkJugg2(1)`、キー Ը＝JUGGERNAUT v2 と同じ体で、袋が巨大・鎧は背中の細い列だけ＝「すかすか」（ユーザー） → v3 同じキー Ը＝袋の付け根と肩の板・袋を締める筋を足す） [ ] JUGGERNAUT（`brokkr^`。v1 `mkJugg`、キー Բ は「違うムシに見える」（ユーザー）で不採用 → v2 `mkJugg2`、キー Է＝小さいバクダンムシと同じ体（4本脚・丸い袋1つ・背中の殻）に厚い鎧の板。決まり） [ ] ハイブ（`mkHive(大きさ,起きているか)`、キー Գ 閉じ・Դ 開き・Ե／Զ 3サイズの並び）。ハイブは Tripo で「芯（閉じ）・芯（開き）・煙突」の3つだけ作り、置く数で小型（芯だけ）・中型（煙突3本）・大型（台＋煙突5本＋小さい芯2つ）にする
  - 2026-12-23：5つとも GPT の絵が決まり、切り分け済み（`gemini/megaton_v1`・`juggernaut_bug_v1`・`hive_closed_v1`・`hive_open_v1`・`hive_chimney_v1`）。切り分けの設定：JUGGERNAUT `YM=484 XB=504 XT=510`、MEGATON `YM=498`、閉じた核 `YM=485`。開いた核の背面は GPT が正面と同じ絵を描いた（5本の爪なら裏は爪が真ん中）ので使わず、Tripo は正面・右・斜めの3枚。次は Tripo（ユーザー）
  - 2026-12-23：[x] Tripo の GLB 5つを取り込み（`tripo/megaton_v1_hd.glb`・`juggernaut_bug_v1_hd.glb`・`hive_closed_v1_hd.glb`・`hive_open_v1_hd.glb`・`hive_chimney_v1_hd.glb`）。`tools/bomber-hive.py` で5体まとめて作り直せる。BUILD 771 でテスト版へ（`WIP.nest2`）。公開のときは WIP から外す
- ホームの格納庫（新規・2026-12-09）：🔶 図形 ✅（`gpt_inputs/hangar_blockout.png`、`shapes.html` の `mkHangar`）→ 部屋全体の絵 ✅ → 部品の三面図 ✅（塔・シャッター・リフト：`design/hangar_*_v1_sheet.png`、＋武器の棚 `hangar_rack_v1`・工具ワゴン `cart`・ドラム缶 `drums`・木箱 `crates`（この3つは自由な配置の絵だったので、見出しの文字を避けて1枚ずつ切り出した）。切り分け済み `design/gemini/hangar_*_v1_*.png`）→ Tripo ✅ シャッター `w_hsh`・武器の棚 `w_hrk`・工具ワゴン `w_hct`・木箱 `w_hcr`・ドラム缶 `w_hdr`（小物3つは4000三角形に減らした）→ ゲームに組み込み ✅（`buildHangar`、BUILD 339。2026-12-09 BUILD 356 で本番に公開）。足場の塔 `w_htw` ✅（9,690三角形・1024px）。リフトがせり上がる演出 ✅（`hgTick`、BUILD 341）。壁・床・天井のテクスチャ ✅（`tex/hangar_{floor,wall,ceil}.jpg`、元の絵は `design/tex_src/`）。リフト `w_hlf` ✅（Tripo。`tools/split-lift.py` で枠＋留め具／扉2枚に切り分け、切り口に側面を足した。9,020三角形・1024px）。ピストン `w_hpis`（3,000三角形）・クレーン `w_hgcr`（梁を長さ方向に伸ばして部屋の幅に。5,000三角形）・蛍光灯 `w_hlamp`（800三角形・光る部分のマップ付き、56本を1回で描く）✅（Tripo、どれも512px）。梁 `w_htr` ✅（Tripo、900三角形・512px。6m の区間を 7列×8個、InstancedMesh 1つ）。壁の下の帯 `w_hwb` ✅（Tripo、1,200三角形・512px。8m の区間を4面に22個、InstancedMesh 1つ）。縦穴の内側は天井のテクスチャを流用 ✅。格納庫に残る図形：リフトのリング状の補助の箱なし、天井の板（テクスチャの平面）のみリフトは真上の図をテクスチャにしてゲーム側で作る。床が開いて機体がせり上がる演出はゲーム側で作る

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

## E. 演出用のモデル（2026-12-15 追加）

出撃の投下演出（`startDrop`・`updateDrop`）で大きく映るが、どちらもコードで組んだ仮の形のまま。

- [ ] 母艦（`buildShip`・今は Meshy の `w_ms`）：🔶 図形 ✅（`gpt_inputs/mothership_blockout.png`・腹 `mothership_belly_blockout.png`、`shapes.html` の `mkShip`、キー `Ω`／腹 `Δ`）→ プロンプト ✅（`prompts.md` E-1）→ GPT ✅（`design/gemini/mothership_v1_gpt.webp`、切り分け済み `mothership_v1_{front,right,back,q}.png`。XT=447 XB=452）→ Tripo ✅（`tripo/mothership_v1_hd.glb`）→ テスト版 ✅（`w_ms2`、WIP `ship2Model`）。腹に投下口 8つ（2列×4、ポッドの板の `DROP BAY 07`）・機首の下に裁きの光の発射口。※2026-12-15 から機体は降下ポッド `dropPod` に入るので、下の「コンテナの下に吊る」は古い。
  - 旧メモ：：箱と円柱を組んだ古い作り。投下のときは、側面に並んだコンテナ（片側5個、`shipBoxes`、底の扉が開く）のうち、右側の真ん中（`DROPBOX`）の下に機体を吊る
  - 決まり：機体を吊るす場所がはっきり分かる形にする（今はコンテナの影で、吊られた機体の上半分が隠れて見えない）。待機シーンのカメラは母艦の外側の斜め下から（`updateDrop` の前のカメラ）
- [ ] 投下クレーン（降下ポッドの中の肩クレーン、`buildPod` の `cls`）：🔶 図形 ✅（`gpt_inputs/dropcrane_blockout.png`、`mkDropCrane`、キー `Σ`／開いた形 `Φ`）→ プロンプト ✅（`prompts.md` E-2）→ GPT ✅（`design/gemini/dropcrane_v1_gpt.webp`、切り分け済み `dropcrane_v1_*.png`。YM=503）→ Tripo ✅（`tripo/dropcrane_v1_hd.glb`）→ テスト版 ✅（`w_dcr`、WIP `ship2Model`。`body`・`mid`・`head`・`jaw` に分けた）。片側1本だけ作り、ゲームで左右反転。
  - 旧メモ：：今は黄色い箱を組んだ仮の形。左右2本の腕が上から降りて、つかみ具で機体の肩をつかむ。「降下！」でつかみ具が外へ開き、腕が上へ引っ込む
  - 決まり：機体ごとに幅が違うので、腕の間隔は機体の幅に合わせて動かす（今は `hw`）。つかみ具が開く動きが見えるように、パーツを分けておく（腕・つかみ具）

---

## D. まだ形が決まっていないもの（作れるのは設定が決まってから）

- マップ4 キャニオン（採掘場の跡地）のボス（2〜3体が同時に出る）と小物
- マップ5 化学プラントのボス ORIGIN
- Helix の音響兵器（新しい武器の案。2026-12-08、スミター用に作った「白い殻＋八角形の集音ベル」の形を、熱線には合わないので音響兵器に回すことにした。下書きは `docs/design/gpt_inputs/sonic_idea_blockout.png`。性能・名前は未定）

---

## Tripo のクレジット

**2026-12-07：実際に買ったのは Pro（2000クレジット・1か月）。** Max プランで考えていた約300回は作れないので、初期機体（Vanguard・Strider・Tempest・Squall）→ 図形まで決まったボディ・ドライブ（Cerberus・Legion・Dragoon・Bastion・Juggernaut）の順に作り、それ以外は今のモデルを使う。最初の1体で、画像生成と3D化が1回何クレジットかを記録して、残りの予定を決め直す。
- 三面図から3D（H3.5 プレビュー版・テクスチャ 2K・ライティング除去オン・ポリゴン 20000・パーツ分けとウルトラメッシュと PBR はオフ）：**1回 40クレジット** → 2000で約50回。「パーツごとに生成」のお試し1回は Dragoon（レールと台車を分ける）に取っておく

## 公開の順番（案）

1. 初期機体（Vanguard・Strider・Tempest・Squall）
2. ほかのボディ・ドライブ・武器（メーカーごと）
3. 雑魚とボス（マップごと）
4. マップの小物（マップごと）
5. B の作りかけを、それぞれの新パーツとして公開するときに
- ミミのドローン（2026-12-24）：[ ] 図形モデル3案を見せて、ユーザーが選ぶ段階（`gpt_inputs/mimi_options.png`、`shapes.html` の `mkMimi(1〜3)`、キー ア＝A 立ち耳／イ＝B 長い耳／ウ＝C たれ耳、エ＝今の仮モデル）。共通：水色の目、あごのマシンガン、背中に特大ミサイル1本、ヒートレーザーのレンズ
  - 2026-12-24 ユーザー：最初の見た目は A（ベーシック）。あごのマシンガンは削除。スキンの要素を足したい。悩み＝ミサイルなどスキルの見せ方 → 基本形（キー カ、`mkMimi4()`）と見せ方3案（キー キ〜ソ、`gpt_inputs/mimi_skill_options.png`：1 光でつくる／2 おとものビット／3 体に内蔵）を見せた段階
  - 2026-12-24：見せ方は「1 光でつくる」に決定（演出はテスト版に入れた）。[x] 図形モデル `gpt_inputs/mimi_v1_blockout.png`（キー カ） [x] プロンプト（`prompts.md` の最後） [x] GPT の絵（2026-12-24、切り分け `gemini/mimi_v1`、`YM=488`） [x] Tripo・取り込み（`w_mimi`、BUILD 814）。ひさしの上の短い棒2本は、輪の骨組みを GPT が棒に描いたもの（横の図にはない）。できてしまったら消す。取り込むとき耳は別部品に（向きを動かす）
  - ミミのスキン1「旧時代のドローン」：[x] 図形 `mimi_sk1_blockout.png` [x] プロンプト（`prompts.md` の最後） [x] GPT の絵（切り分け `gemini/mimi_sk1`、`XT=547 XB=547`） [x] Tripo（ユーザー） [x] 取り込み（輪の中は Tripo の出来に関係なく切り取り、作ったプロペラを入れて回す）と着せかえの画面 済み（BUILD 815）
  - ミミのスキン「ブラウン管テレビ」：[x] 図形 `mimi_tv_blockout.png` [x] プロンプト（`prompts.md` の最後） [x] GPT の絵（切り分け `gemini/mimi_tv`、`YM=507`） [x] Tripo（ユーザー） [x] 取り込み（画面の顔はゲームで描く） 済み（BUILD 815）
  - ミミのスキン「リング」：[x] 図形 `mimi_ring_blockout.png` [x] プロンプト（`prompts.md` の最後） [x] GPT の絵（切り分け `gemini/mimi_ring`、`YM=502`、背景グレー） [x] Tripo（ユーザー。輪と玉の間が膜でふさがっていないか見る） [x] 取り込み 済み（BUILD 815）
