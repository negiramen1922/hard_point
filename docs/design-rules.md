# HARD POINT デザインの決まり

機体パーツ（ボディ・ドライブ・武器）とエイリアンを作り直すときの決まり。
新しいモデルを作るときは、ここを読んでから始める。決まりを変えたらこのファイルも直す。

---

## 0. 本番に出ているもの（2026-12-06 時点）

デザインの見直しは、まず本番に出ているものだけを対象にする。テスト版だけのもの（`WIP` に入っているもの）は後回し。
**パーツの名前・中身が変わったら、この表も必ず直す。**

### ボディ（7）
| 名前 | コード上のid | メーカー | 今のモデル |
|---|---|---|---|
| Vanguard（初期機体） | `std` | ATLAS | `w_vang` |
| Phantom | `lite` | ATLAS | `w_phan` |
| Cerberus | `cerb` | ATLAS | `w_cerb` |
| Legion | `quad` | Valkyrja | `w_legion` |
| Dragoon（旧 Chimera。Chimera はもうない） | `chim` | 東方重工 | `w_drag` |
| EBB-13 Bastion | `fort` | Helix | `w_fort` |
| Lancelot | `lanc` | Knight Rounds | `w_lanc`・盾 `w_lsh` |

### ドライブ（6）
| 名前 | id | メーカー | 今のモデル |
|---|---|---|---|
| Strider（初期機体） | `bip` | ATLAS | `w_vlegs` |
| Dragonfly | `drone` | ATLAS | `w_dfly` |
| Tarantula | `spider` | ATLAS | `w_tar` |
| Quake（コード上の元の名前は Grasshopper） | `rev` | Valkyrja | `w_qk` |
| EBD-5 Juggernaut | `tank` | Helix | `w_jug` |
| Chariot（コード上の元の名前は Centaur） | `horse` | Knight Rounds | `w_hrs` |

### 武器（13）
| 名前 | id | 重／軽 | メーカー | 今のモデル |
|---|---|---|---|---|
| Tempest（初期装備） | `gat` | 重 | ATLAS | `tempest` |
| Squall（初期装備） | `mini` | 軽 | ATLAS | `tempest` の上半分を0.78倍で流用。**専用モデルなし** |
| Volley | `rkt` | 軽 | ATLAS | `w_rkt` |
| Trident | `pod` | 重 | ATLAS | `w_pod` |
| Arc Chain | `tesla` | 軽 | ATLAS | `w_tesla` |
| Behemoth | `cannon` | 重 | Valkyrja | `w_cannon` |
| Hammerhead | `burst` | 重 | Valkyrja | `w_burst` |
| Breacher | `shot` | 軽 | Valkyrja | `w_shot` |
| Inferno | `flame` | 軽 | Valkyrja | `w_flame` |
| Gemini | `twin` | 重 | 東方重工 | `w_twin` |
| Swarm | `msl` | 軽 | 東方重工 | `w_msl` |
| Solar Lance | `beam` | 重 | Helix | `w_beam` |
| Smelter | `melt` | 重 | Helix | `w_melt` |

### エイリアン（DEAD CITY・SCORCHED DUNES）
- 雑魚：Surtling（`drone`）・Draugr（`bug`）・Garm（`hound`）・Huginn（`jelly`）・Muspel（`mort`）・Ullr（`snip`）・Svalinn（`shld`）
- 砂漠の雑魚：Skoll（`w_sko`）・Logi（`logi`）・Dvalin（`dval`）
- ボス：FENRIR（`fenrir`）・NORN QUEEN（`spider`）・JORMUNGANDR（`arma`）・HRUNGNIR（`w_hru`）・NIDHOGG（`w_nid`）・SURTR（`w_sur`）
- FROST HARBOR はまだ公開していない（`rel:false`）ので後回し

---

## 1. 全体の決まり

### 1-1. 目指す見た目
- **重厚な工業メカ。** 厚い装甲板、太い関節、油圧シリンダー、ボルト、溶接の継ぎ目で「重さ」を出す。
- **薄い板や小さな箱を貼り付けない。** 部品は「本体から生えている」ように作る。浮いた箱、意味のない四角い出っぱりは使わない。
  - 悪い例：Squall の弾倉を隠すために、コードで箱のカバーを貼っている（`index.html` の `tempestModel` の側面カバー）。作り直したら消す。
- **使い込まれた量産兵器。** 新品のピカピカではなく、塗装のはげ、すす、こすれ跡がある。ただし汚しは控えめにして、形が読めることを優先する。

### 1-2. 形の読みやすさ（スマホ横持ちで遊ぶ前提）
- 画面での機体はかなり小さい。**シルエット（黒く塗りつぶした形）だけで何のパーツか分かる**ようにする。
- 情報を3段階で考える。
  1. **大きな形（シルエット）**：ボディの輪郭、肩の張り、脚の本数と曲がり方、武器の砲身の数と太さ。ここで個性を出す。
  2. **中くらいの形**：装甲の分け方、関節、マガジン、排熱口。
  3. **細かい形**：ボルト、パネルの線、警告マーク。見えなくても困らないので、凝りすぎない。
- **前後が一目で分かる**ようにする。前はカメラ（目）と銃口、後ろはスラスターと排気。

### 1-3. 大きさの比率
- 基準は Vanguard＋Strider。ほかのボディ・ドライブはこれと比べた比率で決める。
- 軽量級（Phantom・Dragonfly）は細く小さく、重量級（Bastion・Cerberus・Juggernaut・Tarantula）は横幅を広くする。**重さの数値と見た目の太さをそろえる。**
- 武器の大きさ：重武器はボディの肩幅くらいの長さ、軽武器はその6割くらい。

### 1-4. 色（塗装システムに合わせる。重要）
ゲームの塗装は、テクスチャの色を3種類に分けて塗り替えている（`index.html` の `paintMat`）。

| テクスチャ上の色 | 塗り替わる先 | 初期塗装 Bone での色 |
|---|---|---|
| 彩度が低い明るい色（白〜明るいグレー〜ベージュ） | メイン色（装甲） | `#cfc6b4` |
| 彩度が低い暗い色（暗いグレー〜黒） | サブ色（フレーム・関節・砲身） | `#3b3e46` |
| 彩度が高い赤〜オレンジ | アクセント色（ライン・警告表示） | `#ff5a1f` |

- **モデルのテクスチャは、必ず Bone 塗装の3色で作る。** それ以外の色（青や緑の装甲など）を使うと、塗装を変えたときに変わらなかったり、色がまだらになったりする。
- 中間の明るさ（グレーの真ん中あたり）は、どちらにも振り分けられず汚く見える。**装甲は明るく、フレームは暗く、はっきり分ける。**
- アクセントは面積の5〜10%まで。ライン・縁取り・番号・警告マークに使う。
- 発光（`em`）：カメラ・センサー・排熱・エネルギー部分だけ。光る色はメーカーごとに決める（2章）。

### 1-5. ゲームに入れるための作り方
- **動く部品は分けて作る。** 今のコードが部品ごとに動かしている所は、新しいモデルでも分ける。
  - ドライブ：左右の脚それぞれを「もも」「膝から下（足先を含む）」に分ける（Quake は「もも」「すね」「足先」）。脚の付け根と膝の位置がそろっていること。
  - ガトリング：「本体」「回る砲身」「マガジン（リロードで外れる）」を分ける。
  - ボディ：一体でよい。武器を持つ手の位置、背中のポッドの位置を記録しておく。
  - ボス：脚を振るものは脚を分ける（HRUNGNIR のように）。
- 正面は +Z、上は +Y。地面に立つものは足の裏を Y=0 に置く。
- ゲームに入れる前に `tools/compress-models.py` で軽くする（`CLAUDE.md` の「モデルの軽量化」）。
- 新しいモデルは、まず `WIP` のフラグでテスト版だけに出し、本番とテスト版で見比べてから公開する。

---

## 2. メーカーごとの決まり

| メーカー | 形の特徴 | 素材・仕上げ | 発光色 | 例 |
|---|---|---|---|---|
| **ATLAS Corp**（アメリカ・大量生産） | 角ばった大きな面と面取り。部品を増やして解決する。左右対称。同じ部品の使い回し（同じ形の装甲板・同じボルト） | プレス鋼板、ステンシルの番号と警告文字、量産品らしい均一さ | 黄みのオレンジ | Vanguard, Strider, Tempest |
| **Valkyrja Industrial**（北欧・前線の転用） | 寄せ集め。左右非対称でもよい。後付けの装甲板、溶接跡、むき出しの配管。重機・戦車の部品をそのまま使う | 厚い鋳鉄、補修の継ぎ当て、汚れ多め | 白っぽい黄（作業灯のような色） | Legion, Quake, Behemoth |
| **東方重工**（日本・変形好き） | 変形の継ぎ目とスライドレールが見える。折りたためる形。細かいパネル分け | 精密な機械部品、和風の模様は控えめに | 水色 | Dragoon, Gemini, Swarm |
| **Helix Biodynamics**（エネルギー・生き物まね） | 曲面が多い。生き物の骨格・殻・筋肉のような形。継ぎ目が少ない | なめらかな装甲、内部が光るリング・コア | シアン〜青白 | Bastion, Juggernaut, Solar Lance |
| **Knight Rounds**（イギリス・騎士） | 甲冑の形。兜、肩当て、盾、紋章。縦に伸びる線 | 磨いた金属、縁取り、リベット | 金色がかった白 | Lancelot, Chariot |

- 同じメーカーのボディ・ドライブ・武器は、**並べて同じ会社の製品に見える**こと。装甲の分け方、ボルトの形、アクセントの入れ方をそろえる。
- 組み合わせて設計されたペア（Vanguard／Strider、Cerberus／Tarantula など、`docs/lore.md` の表）は、つないだときに一体に見えるようにする。

---

## 3. エイリアンの決まり

- **生体機械。** 生き物の体に、取り込んだ金属・機械が混ざっている（`docs/lore.md`）。HP機（人間側）とは素材感をはっきり変える。
  - 人間側：平らな面、直線、塗装、文字
  - エイリアン：曲面、殻、筋、ぬめり。取り込んだ金属片やケーブルが体から突き出ている
- **弱点や光る部分は、プレイヤーの色と混ざらない色にする。**
  - プレイヤーの弾：オレンジ。HP機の発光：上の表のメーカーごとの色
  - エイリアンの発光：赤紫〜毒々しい緑を基本にし、マップごとに少し変える（砂漠は溶岩のオレンジ赤、港は氷の青白）
  - Ullr の狙撃ビームの赤は「危ない」の合図なので、ほかのエイリアンの発光に赤を使いすぎない
- 雑魚は**種類ごとにシルエットをはっきり変える**（爆発虫＝小さく丸い、猟犬＝低く長い、浮遊型＝上下に長い、装甲型＝盾で四角い、など）。遠くからでもどれか分かること。
- ボスは雑魚の何倍も細かく作る。名前の元になった北欧神話の怪物を、生体機械として表現する。

---

## 4. 作り方の流れ

1. **図形だけのデザイン案**：箱・円柱・くさびなどでシルエットと比率を決める（three.js で組み、正面・横・後ろの画像を書き出す）。ここではまだ細かい形は作らない。
2. **画像生成AIで三面図にする**：1 の画像を参考画像として渡し、この決まりに沿った細かい三面図（正面・横・後ろ）を描かせる。
   - 背景は白一色、影は少なめ、カメラは正投影（パースなし）、3枚とも同じ大きさ・同じ高さで並べる
   - 色は Bone 塗装の3色（1-4）
   - 指示文の例（英語の方が通りやすい）：
     `Orthographic turnaround sheet of a heavy industrial bipedal combat mech upper body, front view, side view, back view, same scale, plain white background, flat lighting. Thick chamfered armour plates in light bone white, dark gunmetal frame and joints, small orange accent stripes. Mass-produced American military hardware, stencilled serial numbers, hydraulic pistons. Follow the proportions of the reference image exactly.`
3. **Tripo で3Dにする**：三面図から3Dモデルを作る機能（マルチビュー）を使う。前と後ろの2枚が一番安定する。横の絵は、前と後ろの絵と形が合っているときだけ足す。
4. **部品分け**：1-5 のとおりに動く部品を分ける。
5. **軽くしてテスト版に入れる**：`compress-models.py` で軽くし、`WIP` でテスト版にだけ出して、今のモデルと見比べる。

### やり直す順番
1. 初期機体：Vanguard ＋ Strider ＋ Tempest ＋ Squall（Squall は専用モデルを作り、箱のカバーをなくす）
2. 雑魚エイリアン（DEAD CITY の7種）
3. ほかのボディ・ドライブ・武器（メーカー単位でまとめて作ると統一しやすい）
4. ボス
