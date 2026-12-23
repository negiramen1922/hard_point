# 演出の参考ゲームの分析（HARD POINT の参考メモ）

ユーザーが「演出の参考」に挙げた5本：アーマード・コア、War Robots、Mech Arena（メカリーナ）、Battle of Titans（B.o.T）、Armor Attack。
ねらいは**見せ方・手ごたえの仕組みを借りること**。名前・機体や敵のデザイン・UIの見た目はまねしない。

調べた範囲（2026-12、Web検索。ストアの説明・レビュー・攻略記事）で書く。
**確かめられなかったことは「未確認」と書く**。作品ごとの細かい数値は書かない（版で変わる）。

---

## 1. アーマード・コア（特に最新作 VI）

コンシューマのメカアクション。パーツを組んだ自機でミッションに出る、ひとり用が中心。5本のうち、演出・手ごたえの作り込みがいちばん深い。

### 演出・手ごたえの芯
- **スタッガー（衝撃の溜まり）**：攻撃ごとに敵の「衝撃ゲージ」が溜まり、満タンで敵が数秒よろける。よろけた間は大ダメージ（直撃の補正）が入る
  - 「削る → 崩す → 大技を叩きこむ」の**山場が1戦の中に何度も来る**。崩れた瞬間がはっきり見える（ゲージ・よろけモーション・音）
  - ゲージは時間がたつと戻るので、**攻め続ける理由**になる
  - 反面、「崩しやすい武器ばかりになる」「狙撃などが弱い」という不満の声もある（プレイヤーの意見）
- **アサルトブースト（一直線の高速接近）**：突っこむ間は受ける衝撃が減る。ブーストからのキックで崩しやすい
  - 「離れた敵へ一気に詰める」動きそのものが見せ場。風切り・炎・カメラの揺れで速さを見せる
- **クイックブースト（短い横っ飛び）**：敵の大技を見てから避ける。避けた瞬間が気持ちいい
- **ボスの大技が読める**：溜め・光・音などで「来る」と分かる → 避ける → すきに崩す、の流れ

### 出撃前後の見せ方
- ガレージで組んだ機体を、出撃前の画面で大きく見せる（自分の機体への愛着）
- ミッションの説明（ブリーフィング）を声つきで聞いてから出る
- 終わったら報酬の計算（報酬から弾薬・修理の費用を引く）を表で見せる（シリーズの伝統。VI でも同じかは未確認）

### HARD POINT にあるもの・借りられるもの
- 既にある：ボスの「チャンス」（`bossChanceOn`、被ダメ1.5倍・CHANCE 表示）と「ピンチ」（`bossDanger`）。考え方は近い
- 借りられる：
  - **崩しをゲージで見せる**。今のチャンスは条件で入るが、「プレイヤーの攻撃で溜めて崩した」と分かると手ごたえが増す
  - **崩れた瞬間の演出を強くする**（ヒットストップ・大きいよろけ・専用の音）
  - **一気に詰める移動**の速さを、画面の効果（集中線・揺れ）で見せる

---

## 2. War Robots（Pixonic）

スマホ中心の 6対6 メカ対戦。歴史が長く、更新でグラフィックが HD 化・60fps 対応された。

### 演出・手ごたえの芯
- **重い機体**：歩きはゆっくり（「動きが遅い」というレビューもある）。その分、1歩ごとの重さ・巨大さが出る
- **ハードポイント（武器を付ける所）の数と組み合わせ**が機体の個性。格納庫で武器を付け替えて比べる時間が長い、とレビューにある
- **機体ごとの特殊能力**（手で使う・使ったら待ち時間）。能力が機体の役割を決める
- **タイタン**：1戦に1回だけ出せる超大型機。ゲージを溜めると出せる（ゲージが光って知らせる）。「切り札が来る」山場になる
- 1戦に何機か持ちこみ、やられたら次の機体で出直す
- 不満：課金の差（プレイヤーの意見が多い）

### HARD POINT にあるもの・借りられるもの
- 既にある：ボディごとの能力・武器の付け替え・格納庫
- 借りられる：
  - **ゲージを溜めて1回だけ使える切り札**（「来た！」と分かる光・音つき）。ソロ用なら、強い一撃や一時的な強化など
  - **格納庫で比べやすくする**（並べて数値を見る、など）
- 借りないもの：遅い移動（HARD POINT はもっと速く動くゲーム）

---

## 3. Mech Arena（メカリーナ、Plarium）

スマホ中心の速めのメカ対戦。5対5の拠点取り・デスマッチ、2対2、1対1など（モードの数え方は資料で違う）。

### 演出・手ごたえの芯
- **機体ごとの能力がはっきり違う**：体当たりで突っこむ、ジャマーで敵の照準を目つぶし、一時的に透明、範囲で敵を止める、など
  - 能力が「見て分かる」（突進・煙・透明の揺らぎ）。**何をされたかが画面ですぐ分かる**
- パイロットで数値（ダメージ・リロード・能力の回復）が上がる
- 動きが軽く、テンポが速い。「軽く動く」というレビューがある
- 不満：シーズンごとに強い武器が出て古い武器が使われなくなる、マッチングなど（プレイヤーの意見）

### HARD POINT にあるもの・借りられるもの
- 借りられる：
  - **敵の能力を「見て分かる」形にする**。新しい敵を足すとき、何をしてくるかが一目で分かる見た目・前ぶれを付ける（ガトリングドローンの赤い線はこの考え方）
  - プレイヤーが**状態異常を受けたとき**（目つぶし・止められる）は、画面全体の効果で分かるようにする

---

## 4. Battle of Titans（B.o.T、Red Button）

スマホのメカ対戦（チーム戦）。**調べて分かったことは少ない**（新しい詳しいレビューが見つからなかった）。

### 分かったこと
- 1戦 5〜10分。やられたら別の機体で出直す
- 軽・中・重の機体。軽い機体は体力・火力が低い代わりに、速さ・ジャンプなどの能力を持つ
- 右下のボタンで機体ごとの特殊能力（ダッシュ・ジャンプなど）
- 役割：支援（砲撃）・タンク・突撃・偵察
- 「スマホとしては絵がとても良い」「戦闘の手ごたえが良い」というレビュー（2018年ごろが中心）

### 未確認
- 当たったときの見せ方・カメラなど、演出の細部。実際の動画を見ないと書けない

### 借りられるもの（分かった範囲で）
- **重い・軽いの差を、速さだけでなく動き（ジャンプの高さ・着地の重さ）で見せる**。HARD POINT のボディの差を、見た目でもっと分かるようにするときの参考

---

## 5. Armor Attack（KEK Entertainment）

5対5のチーム戦。**ロボット・戦車・ホバー（浮いて走る車両）が同じ戦場で混ざる**のが特徴。開発は元EA・Ubisoftの開発者たち（発表記事より）。PC・Mac・スマホ。

### 演出・手ごたえの芯
- **乗り物の種類（歩く・走る・浮く）で動きの見た目と手ごたえが違う**
- 能力：範囲の危険地帯を置く、障害物を置く、透明になって待ち伏せ、高い所から見張る、など
- 地形（回りこみ・高い所）が大事。ストアでは「激しいが、ゆっくりめ」と書いている
- 「勢力ごとに武器や遊び方が違う」「絵と手ごたえが良い」というレビュー
- 不満：マッチングの差、課金、味方にAIが混ざる、操作（スロットル・スティック）が使いにくい、端末が熱くなる
- 一部の記事に「マップの形が変わる」「AIの巨大ボスがいるマップ」という話がある（他の資料と合わないので未確認）

### HARD POINT にあるもの・借りられるもの
- 借りられる：
  - **動き方の違う敵を混ぜる**（歩く・転がる・浮く・飛ぶ）。それぞれ違う動きの見た目で、遠くからでも何か分かる
  - **置いて使う能力**（危険地帯・壁）は、敵の技にもプレイヤーの技にも使える
- 気をつけること：スマホでの操作のしにくさ・発熱が不満に出ている。HARD POINT も、スマホ横向きの操作と重さを確かめ続ける

---

## 6. まとめ：HARD POINT で優先して借りたい演出

5本に共通していて、HARD POINT に合うもの：

1. **山場をはっきり見せる**：崩し（AC）・切り札（War Robots のタイタン）。「今が攻めどき」「来た！」が光・音・揺れで分かる
2. **何をされたか・何が来るかが一目で分かる**：敵の技の前ぶれ（AC のボスの溜め、Mech Arena の能力の見た目）
3. **重さ・速さの差を動きで見せる**：重い機体の1歩、軽い機体のジャンプ、一直線の高速接近
4. **出撃前後の見せ方**：組んだ機体を大きく見せる、結果を表で見せる（HARD POINT は格納庫のリフト・降下・リザルトがある）

PvP の作り（マッチング・課金・機体の持ちこみ数）は HARD POINT（ソロ・協力のPvE）と違うので借りない。

---

## 出典（2026-12 の検索）

- アーマード・コア VI：
  [Bandai Namco「三つのポイント」](https://en.bandainamcoent.eu/node/8726)、
  [同 初心者ガイド](https://en.bandainamcoent.eu/armored-core/news/armored-core-6-fires-of-rubicon-beginners-guide-basic-strategy-and-combat-theory)、
  [GIGAZINE レビュー](https://gigazine.net/gsc_news/en/20230825-armoredcore-vi-fires-of-rubicon-review)、
  [Escapist（スタッガー）](https://www.escapistmagazine.com/how-stagger-meter-work-armored-core-6/)、
  [Steam 掲示板](https://steamcommunity.com/app/1888160/discussions/0/3820795505280359324)
- War Robots：
  [Pocket Gamer](https://www.pocketgamer.com/war-robots/review/)、
  [TurboGeek](https://www.turbogeek.co.uk/?p=9349)、
  [app-tipps](https://app-tipps.com/war-robots-review)、
  [5.6 更新（タイタン）](https://warrobots.com/en/posts/305)、
  [The Nerd Stash（タイタン）](https://thenerdstash.com/how-to-get-titans-in-war-robots)、
  [Early Guides](https://earlyguides.com/war-robots/combat)
- Mech Arena：
  [Google Play](https://play.google.com/store/apps/details?id=com.plarium.mechlegion&hl=en&gl=US)、
  [公式フォーラム：レビュー](https://forum.plarium.com/mech-arena/702_game-discussion/592295_an-honest-review/)、
  [公式フォーラム：能力](https://forum.plarium.com/mech-arena/702_game-discussion/1414060_abilities/)
- Battle of Titans：
  [EverybodyWiki](https://en.everybodywiki.com/Battle_of_Titans)、
  [minireview](https://minireview.io/shooter/b-o-t)、
  [App Store](https://apps.apple.com/us/app/b-o-t/id1231732980?see-all=reviews&platform=iphone)、
  [Google Play](https://play.google.com/store/apps/details?id=com.rbuttongames.battlemechs&hl=en_US&gl=US)
- Armor Attack：
  [Steam](https://store.steampowered.com/app/2403250/Armor_Attack/)、
  [App Store](https://apps.apple.com/us/app/armor-attack-mech-tank-pvp/id6503348312?see-all=reviews)、
  [Destructoid](https://www.destructoid.com/armor-attack-is-a-new-tactical-mech-shooter-from-former-ea-and-ubisoft-devs/)、
  [gaming.net](https://www.gaming.net/armor-attack-everything-we-know)、
  [TapTap](https://www.taptap.io/app/33694419)
