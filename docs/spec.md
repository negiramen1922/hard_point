# HARD POINT 仕様書

ゲームの仕様をまとめる。**変えたらここも直す**。細かい数値は別のファイルにある（下の「関連ファイル」）。
最終更新：2026-12-09（テスト版 BUILD 337）

---

## 1. 概要

| 項目 | 内容 |
|---|---|
| ジャンル | メカの三人称シューティング（TPS）。ブラウザで遊ぶ |
| 対応 | PC（マウス・キーボード）、スマホ（横向き・タッチ）。PWA（ホーム画面に追加できる） |
| 主人公 | 傭兵パイロット。エイリアンのゲートの破壊を民間軍事会社経由で請け負う（設定は `docs/lore.md`） |
| 遊び方 | ボディ・ドライブ・武器・アビリティを組み合わせて出撃 → ステージの敵を全滅 → スクラップを集めてパーツを買う・強化する |
| 本番 | https://negiramen1922.github.io/hard_point/ （バージョン `1.2.<BUILD>`） |
| テスト版 | https://negiramen1922.github.io/hard_point/test/ （バージョン `1.3.<BUILD>`、セーブデータは本番と別） |

## 2. 技術・ファイル構成

| 項目 | 内容 |
|---|---|
| 本体 | `index.html` 1ファイル（約1.2MB、HTML・CSS・JS すべて）。ビルドの工程はない |
| 3D | three.js r128（`vendor/three.min.js`、約0.6MB） |
| 3Dモデル | `models/<id>.json`。起動後に裏で読み込む（`MODEL_ALL`）。URL に `?v=<中身のハッシュ>`（`const AH`、`tools/asset-hash.py` で更新）を付け、変わったファイルだけ再ダウンロード |
| 地面のテクスチャ | `tex/`（ground_*・macro_* の JPEG） |
| 音 | ファイルなし。Web Audio でその場で合成（ループ音は起動時に作って `SBK` に保存） |
| オフライン | `sw.js`（Service Worker、`VERSION` を上げると古いキャッシュを消す） |
| お知らせ | `news.json` |
| 紹介ページ | `about/index.html`（`models/` のモデルを読んで表示） |
| セーブ | localStorage（`rg_*`。テスト版は `t_rg_*`） |

### 本番に出さない作りかけ
- `const WIP` に入れたもの（ボディ `B`・武器 `W`・ドライブ `G`・見た目のフラグ）はテスト版だけに出る
- `WIP_MODELS`：フラグが立っている間、本番ではそのモデルをダウンロードしない
- マップは `MAPS` の `rel:false` で本番では COMING SOON

### 公開の流れ
作業ブランチ → `test`（テスト版、BUILD を1つ上げる）→ ユーザーの「公開」の合図 → `main`（本番）。詳しくは `CLAUDE.md`。

## 3. ゲームの中身

### 3-1. パーツ（2026-12-09 時点）
| 種類 | 数 | 本番 | テスト版だけ |
|---|---|---|---|
| ボディ | 11 | Vanguard・Phantom・Legion・Bastion・Cerberus・Dragoon・Lancelot | Raptor・Ironside・Gawain・Shepherd |
| ドライブ | 9 | Strider・Quake・Juggernaut・Tarantula・Chariot・Slider・Dragonfly | Rex・Rumble |
| 武器 | 21 | Tempest・Behemoth・Seraph（Solar Lance）・Smelter・Gemini・Hammerhead・Trident・Breacher・Volley・Squall・Swarm・Buckler・Grinder・Inferno・Arc Chain | Gauss・Ion・Nova・Longinus・Chainsaw・Talon |
| アビリティ | 11 | ボディ内蔵（Hailstorm・Sentry・Judgement・Aegis・Overload ほか） | |

- 武器は重武器・軽武器（固定武器もある）に分かれ、ボディのスロットに積む。積載が多いと遅くなる（軽量 0.9未満／適正 0.9〜1.05／過積載 1.05超え）
- 武器の分類（インプラントの対象）：アサルト・近距離・ミサイル・ビーム（`WCAT`）。数値は `docs/weapon-balance.md`
- パーツはスクラップで買う。持っていないパーツは購入確認の画面から試験場で試せる

### 3-2. マップ・難易度
| マップ | 本番 |
|---|---|
| DEAD CITY | ○ |
| SCORCHED DUNES | ○ |
| FROST HARBOR | テスト版だけ |
| RUST CANYON | テスト版だけ |

難易度：NORMAL・HARD（敵HP×1.6、被ダメージ×1.3）・NIGHTMARE（敵HP×2.5、被ダメージ×1.6）。1マップ3ステージ＋ボス。

### 3-3. そのほかの仕組み
- インプラント（`docs/implant.md`）、パーツのレベル、ログインボーナス、デイリーミッション、実績、図鑑、ランキング
- （ここに追記していく）

---

## 4. 3Dモデル・テクスチャ

### 4-1. 決まり（2026-12-09〜）
| 種類 | ポリゴン（三角形） | テクスチャ | 備考 |
|---|---|---|---|
| ボディ・ドライブ | 約 2万（Tripo で 20000） | 1024px | Tripo は 2K で作り、取り込みで縮める |
| 武器 | 約 1万（Tripo で 10000） | 1024px | |
| ボス | 約 1万 | 768px | |
| 雑魚の敵 | 5千〜1万（45m より遠くは軽い版 `<id>L` 約2千に切り替え） | 512px | 軽い版はテクスチャを持たない（元のモデルの材質を使う） |
| 建物・小物 | 0.7千〜1万（遠くは軽い版 `w_<id>L`、ビルは 90m より遠く・外周でさらに軽い `w_<id>F` 約2千） | 512px | |

- 軽い版の作り方：`python3 tools/decimate-model.py models/<id>.json models/<id>L.json 2000 --notex`（敵の動きの情報 `g`・`g2` は一番近い元の頂点からコピー）
- 保存の形：座標・UV を 16bit の整数に（`pq/pr`・`uq/ur`）、テクスチャは JPEG（品質 80〜82）を JSON に埋め込む。ゲーム側の `dqModel` で元に戻す
- 道具：`tools/compress-models.py`（変換。1回だけかける）→ `tools/shrink-tex.py <px> <id>...`（テクスチャを縮める）→ `tools/asset-hash.py`。ポリゴンを減らすのは `tools/decimate-model.py`
- 作り方の手順は `docs/design-workflow.md`

### 4-2. 今のモデル一覧（2026-12-09、BUILD 329）
三角形の数／テクスチャ（本体/発光）／ファイルの大きさ。**本番で読み込むのは 76個・約31MB**（テスト版は FROST HARBOR などが加わり約34MB）。

**機体（v2、GPT → Tripo で作り直した版）**
| モデル | パーツ | 三角形 | テクスチャ | MB |
|---|---|---|---|---|
| w_vang2 | Vanguard | 18,278 | 1024/1024 | 0.63 |
| w_vlegs2 | Strider | 19,180 | 1024/1024 | 0.62 |
| w_phan2 | Phantom | 19,158 | 1024/1024 | 0.63 |
| w_dfly2 | Dragonfly | 19,120 | 1024/1024 | 0.61 |
| w_cerb2 | Cerberus | 18,212 | 1024/1024 | 0.63 |
| w_tar2 | Tarantula | 19,088 | 1024/1024 | 0.62 |
| w_legion2 | Legion | 18,578 | 1024 | 0.61 |
| w_qk2 | Quake | 19,697 | 1024 | 0.64 |
| w_drag2 | Dragoon | 18,646 | 1024/1024 | 0.60 |
| w_sl2 | Slider | 19,278 | 1024 | 0.62 |
| w_fort2 | Bastion | 17,424 | 1024 | 0.59 |
| w_jug2 | Juggernaut | 19,576 | 1024 | 0.63 |
| w_lanc2 | Lancelot | 19,400 | 1024/1024 | 0.57 |
| w_lsh2 | Lancelot の盾 | 18,752 | 1024/1024 | 0.57 |
| w_char2 | Chariot | 19,354 | 1024/1024 | 0.61 |

**武器（v2）**：w_tem2 9,452／w_sq2 9,512／w_rkt2 8,808／w_pod2 9,726／w_tesla2 9,584／w_cannon2 9,514／w_burst2 9,006／w_shot2 8,980／w_flame2 9,154／w_twin2 9,464／w_msl2 9,042／w_beam2 9,770／w_melt2 8,338（どれも 1024px、0.34〜0.45MB）

**敵（512px）**：drone2 5,000／hound2 6,000／bug 10,347／jelly 10,197／snip 10,326／arma 10,355／mort 10,375／shld 8,649・shldN 10,395・shldS 1,609／logi 10,398／dval 10,366／w_sko 10,317／w_ran 10,290／w_kol 10,427／w_dri 10,340／w_mjo 10,294

**ボス（768px）**：spider2（NORN QUEEN）9,718／fenrir 10,370／w_sur 10,430／w_hru 10,399／w_nid 10,438／w_aeg 10,447／w_bal 10,311／w_nag 10,044／w_jcu 10,099／w_ms（マザーシップ）9,969

**建物・小物（512px）**：ビル w_bd1 9,834（遠景 w_bd1L 2,999）・w_bd2 9,724（L 4,000）・w_bd3 9,772（L 5,000）・w_tower 9,665、バリケード w_bar 9,973（L 1,500）、バス w_bus 4,499、ガスタンク w_gas 4,000、ほか街灯・信号・車・がれき・給水塔・壁の角 0.7千〜3千、砂漠の小物 w_d* 2,500〜10,400、港の小物 w_h* 700〜5,000

**読み込まなくなった古いモデル**（ファイルは紹介ページ用に残している）：w_vang・w_vlegs・w_phan・w_dfly・w_cerb・w_fort・w_jug・w_legion・w_drag・w_qk・w_tar・w_lanc・w_lsh・w_hrs、旧武器11本（w_rkt ほか）、旧エイリアン drone・hound・spider（どれも約1万三角形・1024px、合計 16.8MB）

### 4-3. 変化の経緯
| 日付 | 変更 | 結果 |
|---|---|---|
| 〜2026-12-01 | モデルを `index.html` から `models/` に分けて裏で読み込む。座標・UV を16bit化、テクスチャを JPEG に（`compress-models.py`） | |
| 2026-12-06 | 最初の作り直し（図形 → Gemini → Tripo）。機体・武器は約1万三角形・1024px | |
| 2026-12-07 | GPT Image で作り直す方針に。機体は Tripo 20000（約1.9万三角形）・2K、武器は 10000・2K（取り込みで 1024px に） | |
| 2026-12-08 | DEAD CITY の軽量化：街の小物のポリゴンを減らし、ビル・バリケードは遠く（40m／30m）で軽い版に。遠景のビル群は常に軽い版 | 描く三角形 約98万→約45万 |
| 2026-12-08 | 変わったファイルだけ再ダウンロード（`?v=<ハッシュ>`）。大きなダウンロードの前に容量の確認画面 | |
| 2026-12-08 | 新しい機体・武器・エイリアンを本番に（BUILD 308） | 最初のダウンロード 約49〜52MB |
| 2026-12-09 | 古いモデル28個を読み込まないように。テクスチャ：雑魚・建物・小物 512px、ボス 768px（機体・武器は 1024px のまま）（BUILD 326） | 本番の最初のダウンロード 約52.5MB→約30.7MB |
| 2026-12-09 | 雑魚10種（drone2・hound2・bug・jelly・snip・mort・shld・shldN・logi・dval）に約2千三角形の軽い版 `<id>L`（45m より遠く）。ビル3種に約2千の `w_bd*F`（90m より遠く・外周の街）（BUILD 337） | ダウンロード +約0.9MB。敵なしの画面 約44万→約37万三角形、敵70体 約57万→約45万 |

---

## 5. 動作の重さ（描画）

### 5-1. 測り方
`docs/` の外の一時スクリプトで、DEAD CITY に敵を70体出し、Legion（Volley×4）で撃ち続けて、1フレームの描画回数（draw call）と三角形の数を測る（`R.info.render`）。

### 5-2. 記録
| 日付 | 状態 | 描画回数（平均／最大） | 三角形（平均） |
|---|---|---|---|
| 2026-12-09 | 敵70体、撃たない | 136 | 約56万 |
| 2026-12-09 | 敵70体、ロケット連射（改善前） | 420／837 | 約59万 |
| 2026-12-09 | 火花・破片をまとめて描く（InstancedMesh）（BUILD 329） | 294／438 | |
| 2026-12-09 | ミサイルの弾を1つの部品に（9回→1回＋炎と光）（BUILD 329） | 224／314 | 約58万 |
| 2026-12-09 | 煙・敵の弾もまとめて描く（敵6種まぜて70体＋ロケット連射）（BUILD 337） | 154 | |
| 2026-12-09 | 遠くの敵・ビルを軽い版に（敵70体を15〜90mにばらまき、撃たない）（BUILD 337） | 130 | 約57万→約45万（敵なし 約44万→約37万） |

- 火花（最大500個）・破片（最大110個）は1種類につき1回で描く（`imFlush`）
- 煙（最大70個）も1回（1個ずつの透明度はシェーダーに渡す）。敵の弾は見た目（形×色）の種類ごとに1回（画面に向く板をシェーダーで作る）
- 敵は 45m より遠くで軽い版に切り替える（`enemyLod`・`lodTick`、0.25秒ごと）。ボスは切り替えない
- 敵なしでも三角形の多くは街（ビル）。外周の街の近い輪は本物のビルのモデル

### 5-3. 画質の設定
設定の「画質」：高（画素比 最大2）・中（最大1.4）・低（1）。

---

## 関連ファイル
| ファイル | 中身 |
|---|---|
| `CLAUDE.md` | 開発の決まり（公開の流れ、WIP、モデルの軽量化） |
| `CHANGES.md` | 変更メモ（プレイヤー向け） |
| `docs/weapon-balance.md` | 武器の数値・DPS |
| `docs/implant.md` | インプラント |
| `docs/lore.md` | 世界観・メーカー・機体の設定 |
| `docs/design-workflow.md`・`docs/design-rules.md`・`docs/redesign-list.md` | モデルの作り直しの手順・決まり・進み具合 |
| `docs/ideas.md` | アイデア |
