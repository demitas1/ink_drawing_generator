# インク線画データセット生成ツール 実装指示書

## 概要

ノイズ除去モデル用のHR（高解像度）画像データセットを生成するPythonツール。
デジタルインク画をシミュレートした線画をモジュールの組み合わせによって合成する。
紙テクスチャ・インク滲みは対象外。ブラシストロークの質感（筆圧・掠れ・交差部のインク溜まり）はシミュレートする。

---

## ディレクトリ構成

```
ink_dataset_generator/
├── main.py                  # エントリーポイント
├── config.py                # 設定読み込み・CLIオプション処理
├── composer.py              # C1: 合成制御（モジュール選択・配置）
├── modules/
│   ├── __init__.py          # レジストリ管理・自動登録
│   ├── base.py              # 基底クラス定義（StrokeModule, ModifierModule）
│   ├── base_lines.py        # L1, L2, L3
│   ├── modifiers.py         # S1, S2, S3, S4
│   ├── arrays.py            # A1, A2, A3, A4
│   ├── flow_fields.py       # F1, F2, F3
│   └── patterns.py          # P1, P2, P3, P4
├── renderer.py              # cairo による PNG レンダリング
├── settings_default.json    # デフォルト設定ファイル
└── output/                  # 生成画像・メタデータの出力先
```

---

## 実行方法

```bash
# デフォルト設定で実行
python main.py

# 設定ファイル指定
python main.py --options settings.json

# CLIオプションでオーバーライド
python main.py --options settings.json --output-dir ./out --count 50 --size 1024
```

### CLIオプション一覧

| オプション | 型 | 説明 | 対応する設定キー |
|---|---|---|---|
| `--options` | str | 設定JSONファイルパス | - |
| `--output-dir` | str | 出力ディレクトリ | `output.dir` |
| `--count` | int | 生成枚数 | `output.count` |
| `--size` | int | 画像サイズ（正方形、px） | `output.size` |
| `--seed` | int | 乱数シード | `output.seed` |
| `--metadata` | bool | メタデータ出力の有無 | `output.metadata` |
| `--modules` | str[] | 使用するモジュールID（スペース区切り） | `composition.modules` |
| `--max-modules` | int | 1枚あたりの最大モジュール適用数 | `composition.max_modules` |

CLIオプションは設定ファイルの値を**上書き**する。

---

## 設定ファイル仕様（JSON）

```json
{
  "output": {
    "dir": "./output",
    "count": 10,
    "size": 512,
    "seed": null,
    "metadata": false
  },
  "composition": {
    "modules": ["L1", "L2", "L3", "S1", "S2", "S3", "S4",
                "A1", "A2", "A3", "A4",
                "F1", "F2", "F3",
                "P1", "P2", "P3", "P4"],
    "max_modules": 5,
    "min_modules": 2
  },
  "canvas": {
    "background": [255, 255, 255],
    "ink_color": [0, 0, 0]
  },
  "module_params": {
    "L1": { "width_range": [1.0, 4.0], "length_range": [50, 400] },
    "L2": { "width_range": [1.0, 4.0], "control_points": [3, 6] },
    "L3": { "width_range": [1.0, 4.0], "vertex_count": [3, 8] },
    "S1": { "gamma_range": [0.5, 3.0] },
    "S2": { "threshold": 0.8, "alpha_min": 0.1, "noise_freq": 0.05 },
    "S3": { "detect_radius": 10, "growth_rate": 1.5, "diffuse_sigma": 3.0 },
    "S4": { "amplitude": [0.5, 3.0], "frequency": [0.01, 0.05], "octaves": 3 },
    "A1": { "count": [3, 10], "spacing": [10, 60] },
    "A2": { "rows": [2, 6], "cols": [2, 6], "spacing": [20, 80] },
    "A3": { "count": [5, 20], "radius_range": [50, 200] },
    "A4": { "branch_angle": [15, 45], "branch_ratio": [0.6, 0.8],
            "depth": [3, 6], "width_decay": [0.5, 0.75] },
    "F1": { "scale": [100, 400], "octaves": 4, "line_density": [0.01, 0.05],
            "step_size": 3.0, "max_steps": 300 },
    "F2": { "type": ["vortex", "wave", "parallel"],
            "line_density": [0.01, 0.05], "step_size": 3.0, "max_steps": 300 },
    "F3": { "alpha_range": [0.2, 0.8] },
    "P1": { "angle": [0, 180], "spacing": [5, 20], "length_jitter": 0.2 },
    "P2": { "directions": [2, 4], "spacing": [5, 20] },
    "P3": { "shape": ["sphere", "cylinder", "wave", "cone"],
            "spacing": [8, 25] },
    "P4": { "density": [0.001, 0.01], "dot_radius": [1.0, 3.0] }
  }
}
```

---

## モジュール仕様

### カテゴリ：基本線（L系）

すべてのL系モジュールは**修飾モジュール（S系）を受け取れるインターフェース**を持つ。
描画はストローク点列（`List[Tuple[float, float]]`）と各点の線幅（`List[float]`）を返し、`renderer.py` が描画する。

#### L1 直線

- 2点間の線分を生成
- パラメータ：始点・終点（ランダム生成）、基準線幅

#### L2 滑らかな曲線

- 3〜6個のランダム制御点によるBスプライン曲線
- パラメータ：制御点数、基準線幅、線幅変動率

#### L3 角のある曲線

- 頂点列を折れ線として接続。各頂点で角を形成
- パラメータ：頂点数、角の最小・最大角度、基準線幅

---

### カテゴリ：ストローク修飾（S系）

S系モジュールはL系・F系が返す点列・線幅リストを受け取り、変形して返す。
**単独では使用しない。** L系・F系モジュールに対して複数スタック可能。

#### S1 筆圧シミュレーション（Taper）

ストロークの始終端を細くする。

```
w(n) = w_base * taper(n, N)
taper(n, N) = sin(π * n / N) ^ γ
```

- `γ`（gamma）：大きいほど払いが鋭くなる（推奨範囲：0.5〜3.0）
- ストローク中間部には基準幅に対してPerlinノイズによる微小変動を付加

#### S2 掠れ（Dry Brush）

線幅が閾値を下回る区間でアルファ値を低下させる。
Perlinノイズでランダムなタイミングにもアルファをドロップさせる。

- `threshold`：この幅以下でアルファ低下開始
- `alpha_min`：最低アルファ値
- `noise_freq`：ランダム掠れのノイズ周波数

#### S3 インク溜まり（Ink Pooling）

交差点検出および終点付近で線幅を局所的に増加させる。

- 描画後に交差点座標を検出（セグメント交差判定）
- 交差点付近をガウシアンで拡大描画
- `detect_radius`：交差判定半径（px）
- `growth_rate`：線幅増加倍率
- `diffuse_sigma`：ガウシアンσ（px）

#### S4 ジッタ（手ぶれ）

点列の法線方向にPerlinノイズを加算。

```
pos_n' = pos_n + normal_n * Perlin(x_n * freq, y_n * freq) * amplitude
```

- `amplitude`：変位量（px）
- `frequency`：ノイズ周波数
- `octaves`：ノイズオクターブ数

#### S5 中間くびれ（Pinch）

S1の逆効果。ストローク中間部を細くし、両端を太いまま保つ。

```
w(n) = w_base * (pinch_min + (1 - pinch_min) * |cos(π * n / N)| ^ γ)
```

- 両端（n=0, N-1）：`w_base * 1 = w_base`（変化なし）
- 中間（n=N/2）：`w_base * pinch_min`
- `pinch_min`：中間部の最小幅比率（0〜1、デフォルト 0.5）
- `γ`（gamma）：大きいほどくびれが鋭くなる（推奨範囲：0.5〜3.0）

---

### カテゴリ：配置・構造（A系）

#### A1 1次元Array

L1〜L3のいずれかを1次元方向にN個並べる。
間隔・角度・線幅をわずかに変化（±パラメータ変動率）させる。

#### A2 2次元Array

L1〜L3のいずれかを格子状に配置。
行・列ごとにパラメータを線形変化させる。ランダムな変形格子も可。

#### A3 放射状Array

中心点から放射状にN本のストロークを配置。
角度範囲・半径範囲・本数を指定。各ストロークにS系修飾を適用。

#### A4 フラクタル枝分かれ

L-systemまたは確率的再帰分岐による枝状線構造。

- `depth`：再帰深さ（3〜6推奨）
- `branch_angle`：分岐角度（度）
- `branch_ratio`：子枝の長さ比率
- `width_decay`：深さごとの線幅減衰率（0.5〜0.75推奨）
- 末端に近づくほど線幅が細くなり、S2（掠れ）との組み合わせで効果的

---

### カテゴリ：流れ場（F系）

#### F1 Perlin流れ場

各点 $(x, y)$ の角度をPerlinノイズで定義したベクトル場。

```
θ(x, y) = 2π * Perlin(x / scale, y / scale)
dx = cos(θ) * step_size
dy = sin(θ) * step_size
```

複数の開始点から粒子を流し、軌跡をストロークとする。
線密度制御にJobard-Lefer法（既存線からの最小距離 `d_min` を設ける）を適用。

- `scale`：ノイズスケール（大きいほど緩やかな流れ）
- `octaves`：ノイズオクターブ数
- `line_density`：線密度（キャンバスに対する比率）
- `step_size`：1ステップの移動量（px）
- `max_steps`：1ストロークの最大ステップ数

#### F2 設計関数流れ場

解析的に定義した流れ場。

| `type` | 関数 | 特徴 |
|---|---|---|
| `vortex` | `θ = arctan2(y - cy, x - cx)` | 渦巻き |
| `wave` | `θ = sin(x / λ) * π` | 波状の流れ |
| `parallel` | `θ = k * x + c` | 平行線群 |

#### F3 複合流れ場

F1とF2の角度を重み `α` で合成。

```
θ = α * θ_F1 + (1 - α) * θ_F2
```

F1・F2各モジュールのパラメータを内包する。

**共通事項（F1〜F3）：**
各ストロークにS1（筆圧）・S4（ジッタ）を自動適用することを推奨。
F系で生成されたストローク群はA1〜A3の方向支配構造としても利用できる。

---

### カテゴリ：パターン（P系）

#### P1 平行ハッチング

等間隔の平行線群。

- `angle`：角度（度）
- `spacing`：線間隔（px）
- `length_jitter`：線長のランダム変動率
- 各線にS1（筆圧）・S4（ジッタ）を適用

#### P2 クロスハッチング

P1を2〜4方向に重ね合わせる。

- `directions`：方向数
- 各方向の角度は等間隔または指定値
- 密度を線形グラデーションとして変化させる（濃淡表現）

#### P3 輪郭ハッチング（Contour Hatching）

仮想3D形状の等パラメータ線をキャンバスに投影したストローク群。

| `shape` | 生成される線の形状 |
|---|---|
| `sphere` | 同心円状の楕円群（極を外した帯域） |
| `cylinder` | 水平方向の平行楕円群 |
| `wave` | sin曲面に沿った波状の曲線群 |
| `cone` | 頂点から放射状に広がる曲線群 |

- 仮想形状の位置・スケール・投影角度をランダム設定
- 各ストロークにS1（筆圧）を適用

#### P4 点描（Stippling）

Poisson disk samplingによる点の配置。

- `density`：点密度（キャンバス面積に対する比率）
- `dot_radius`：点の半径（px）
- 密度をグラデーションとして変化可能（ランダムな濃淡領域）

---

### カテゴリ：合成制御（C1）

#### C1 ランダム合成（composer.py）

1枚の画像生成フロー：

```
1. 設定から使用可能モジュールリストを取得
2. min_modules 〜 max_modules の範囲でモジュール数 N をランダム決定
3. N 個のモジュールIDをランダム選択（重みなし一様サンプリング）
4. 各モジュールのパラメータを設定範囲内でランダム生成
5. S系モジュールが選択されている場合、L系・F系に自動付与
6. キャンバスに順次描画
7. PNG出力・メタデータ保存（有効時）
```

---

## レンダリング仕様（renderer.py）

- ライブラリ：`pycairo`
- カラーモード：白背景・黒線グレースケール（デフォルト）
- アンチエイリアシング：有効
- 線端処理：`cairo.LINE_CAP_ROUND`
- 線結合処理：`cairo.LINE_JOIN_ROUND`
- アルファ合成：Perlinノイズによる掠れ表現はアルファチャンネルで実装

---

## メタデータ仕様（--metadata 有効時）

各画像と同名のJSONファイルを出力する（例：`image_0001.json`）。

```json
{
  "image": "image_0001.png",
  "seed": 42,
  "size": 512,
  "modules": [
    {
      "id": "F1",
      "params": {
        "scale": 220,
        "octaves": 4,
        "line_density": 0.03,
        "step_size": 3.0,
        "max_steps": 250
      },
      "modifiers": [
        { "id": "S1", "params": { "gamma": 1.8 } },
        { "id": "S4", "params": { "amplitude": 1.5, "frequency": 0.03, "octaves": 3 } }
      ]
    },
    {
      "id": "P2",
      "params": { "directions": 3, "spacing": 12 },
      "modifiers": []
    }
  ]
}
```

---

## 拡張性設計

### 基底クラス（modules/base.py）

全モジュールは以下の2つの基底クラスのいずれかを継承する。

```python
from dataclasses import dataclass, field
from typing import List, Tuple
import numpy as np

@dataclass
class Stroke:
    """1本のストロークを表すデータクラス"""
    points: List[Tuple[float, float]]   # 点列 [(x, y), ...]
    widths: List[float]                  # 各点の線幅
    alpha: List[float] = field(default_factory=list)  # 各点のアルファ値（省略時は全1.0）


class StrokeModule:
    """L系・A系・F系・P系の基底クラス"""
    MODULE_ID: str = ""          # "L1", "A2" など。サブクラスで必ず定義する
    CATEGORY: str = ""           # "L", "A", "F", "P"
    MODIFIER_COMPATIBLE = True   # S系修飾を受け付けるか

    def generate(
        self,
        params: dict,
        canvas_size: Tuple[int, int],
        rng: np.random.Generator,
    ) -> List[Stroke]:
        raise NotImplementedError


class ModifierModule:
    """S系の基底クラス"""
    MODULE_ID: str = ""
    CATEGORY: str = "S"

    def apply(
        self,
        strokes: List[Stroke],
        params: dict,
        rng: np.random.Generator,
    ) -> List[Stroke]:
        raise NotImplementedError
```

### モジュールレジストリ（modules/\_\_init\_\_.py）

`__init__.py` がすべてのモジュールを自動収集し、IDをキーとする辞書として管理する。
**新しいモジュールを追加する際にレジストリ側のコードを変更する必要はない。**

```python
import importlib
import pkgutil
from modules.base import StrokeModule, ModifierModule

STROKE_REGISTRY: dict[str, type[StrokeModule]] = {}
MODIFIER_REGISTRY: dict[str, type[ModifierModule]] = {}

# パッケージ内の全モジュールを自動インポート
for _, module_name, _ in pkgutil.iter_modules(__path__):
    if module_name == "base":
        continue
    mod = importlib.import_module(f"modules.{module_name}")
    for attr_name in dir(mod):
        attr = getattr(mod, attr_name)
        if isinstance(attr, type):
            if issubclass(attr, StrokeModule) and attr.MODULE_ID:
                STROKE_REGISTRY[attr.MODULE_ID] = attr
            elif issubclass(attr, ModifierModule) and attr.MODULE_ID:
                MODIFIER_REGISTRY[attr.MODULE_ID] = attr
```

### 新しいモジュールの追加手順

**ストローク系（L・A・F・P）に追加する場合：**

1. 既存ファイル（例：`base_lines.py`）に追記するか、新規ファイル（例：`my_modules.py`）を `modules/` 以下に作成する
2. `StrokeModule` を継承し、`MODULE_ID`・`CATEGORY` を定義して `generate()` を実装する
3. `settings_default.json` の `composition.modules` リストにIDを追記する
4. 必要に応じて `module_params` にデフォルトパラメータを追記する

```python
# modules/base_lines.py への追記例（L4として追加する場合）
class L4SpiralCurve(StrokeModule):
    MODULE_ID = "L4"
    CATEGORY = "L"

    def generate(self, params, canvas_size, rng):
        # 実装
        ...
        return strokes
```

**修飾系（S）に追加する場合：**

1. `modules/modifiers.py` に追記するか新規ファイルを作成する
2. `ModifierModule` を継承し、`MODULE_ID = "S5"` 等を定義して `apply()` を実装する
3. `settings_default.json` の `module_params` にデフォルトパラメータを追記する

**IDの命名規則：**

| カテゴリ | プレフィックス | 既存最大ID | 次のID |
|---|---|---|---|
| 基本線 | L | L3 | L4 |
| 修飾 | S | S4 | S5 |
| 配置・構造 | A | A4 | A5 |
| 流れ場 | F | F3 | F4 |
| パターン | P | P4 | P5 |

---

## 依存ライブラリ

```
pycairo>=1.24
numpy>=1.24
noise>=1.2     # Perlinノイズ（noise パッケージ固定、noise.snoise2 を使用）
scipy          # Poisson disk sampling, ガウシアン処理
Pillow         # PNG保存補助（オプション）
```

インストール：

```bash
pip install pycairo numpy noise scipy Pillow
```

---

## 実装上の注意事項

- **モジュールインターフェース統一**：全モジュールは `generate(params, canvas_size) -> List[Stroke]` を実装する。`Stroke` は点列・線幅列・修飾リストを保持するデータクラス。
- **乱数管理**：`numpy.random.default_rng(seed)` を使用し、再現性を確保する。シードが `null` の場合はランダム。
- **Perlinノイズ**：`noise` パッケージの `noise.snoise2(x, y, octaves=N)` を使用する（simplex noise、方向バイアスなし）。
- **S3（インク溜まり）**：S1/S2/S4 と同様に、各 L/F/A モジュールのストロークに対して個別に `apply()` を呼ぶ。交差判定は同一モジュールが返したストローク内で行う。
- **S修飾の付与対象**：composer は S系モジュールを L系・F系・**A系**に自動付与する（P系には付与しない）。
- **F系の線密度**：`line_density` が高すぎると描画時間が増大するため、キャンバスサイズに比例した上限チェックを行う。
- **A4（フラクタル）**：再帰深さ6以上は線数が指数的に増加するため、最大本数のハードリミット（例：1000本）を設ける。
