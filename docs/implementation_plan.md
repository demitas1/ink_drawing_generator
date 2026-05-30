# 実装計画

各フェーズは「動作確認できる状態」で完結する。

---

## ✅ Phase 1 — コアインフラ

**目標**: モジュールレジストリと設定ロードが機能すること

| ファイル | 内容 |
|---|---|
| `modules/base.py` | `Stroke` dataclass、`StrokeModule`、`ModifierModule` |
| `modules/__init__.py` | pkgutil による自動レジストリ |
| `settings_default.json` | 全モジュールのデフォルト設定 |
| `config.py` | JSON 設定読み込み + CLI（argparse）パース |

**確認コマンド**:
```bash
python -c "from modules import STROKE_REGISTRY; print(STROKE_REGISTRY)"
# → {}（空辞書、モジュールファイル未追加のため）
```

---

## ✅ Phase 2 — L1 + レンダラー + main.py

**目標**: `python main.py --count 1 --modules L1` で直線入り PNG が生成されること

| ファイル | 内容 |
|---|---|
| `modules/base_lines.py` | L1（直線）|
| `renderer.py` | pycairo レンダラー（per-point 幅・alpha 対応）|
| `composer.py` | モジュール選択・S修飾付与・描画フロー |
| `main.py` | エントリーポイント |

**確認コマンド**:
```bash
python main.py --count 3 --modules L1 --seed 42 --output-dir ./output_test
```

---

## ✅ Phase 3-1 — L2（B スプライン曲線）

**目標**: なめらかな曲線が描画されること

| ファイル | 追加内容 |
|---|---|
| `modules/base_lines.py` | L2（ランダム制御点による B スプライン、scipy.interpolate 使用）|

**確認コマンド**:
```bash
.venv/bin/python main.py --count 3 --modules L2 --seed 42
```

---

## ✅ Phase 3-2 — L3（折れ線）

**目標**: 頂点で角をなす折れ線が描画されること

| ファイル | 追加内容 |
|---|---|
| `modules/base_lines.py` | L3（ランダム頂点を直線で結ぶ折れ線）|

**確認コマンド**:
```bash
.venv/bin/python main.py --count 3 --modules L3 --seed 42
```

---

## ✅ L4（折れ曲線、PCHIP スプライン）

**目標**: L3 と同じ頂点構造で、角を PCHIP スプラインでなだらかに接続した曲線が描画されること

| ファイル | 追加内容 |
|---|---|
| `modules/base_lines.py` | L4（累積距離パラメータ + PchipInterpolator）|
| `settings_default.json` | L4 パラメータ追加 |

**確認コマンド**:
```bash
.venv/bin/python main.py --count 3 --modules L4 --seed 42
```

---

## ✅ Phase 3-3 — S1（筆圧シミュレーション）

**目標**: ストローク両端が細くなり、中間部に微小な幅変動が乗ること

| ファイル | 追加内容 |
|---|---|
| `modules/modifiers.py` | S1（`sin^γ` タイパー + Perlin ノイズによる幅変動）|

**確認コマンド**:
```bash
python main.py --count 3 --modules L1 L2 L3 S1 --seed 42
```

---

## ✅ S5（中間くびれ）

**目標**: ストローク中間部が細くなり、両端が太いまま保たれること

| ファイル | 追加内容 |
|---|---|
| `modules/modifiers.py` | S5（`pinch_min + (1-pinch_min)*\|cos\|^γ` くびれ）|
| `settings_default.json` | S5 パラメータ（`gamma_range`, `pinch_min`）追加 |

**確認コマンド**:
```bash
.venv/bin/python main.py --count 3 --modules L1 S5 --seed 42
```

---

## Phase 3-4 — S4（ジッタ）

**目標**: 点列が法線方向にランダムにブレて見えること

| ファイル | 追加内容 |
|---|---|
| `modules/modifiers.py` | S4（法線方向への Perlin ノイズ変位）|

**確認コマンド**:
```bash
python main.py --count 3 --modules L1 L2 L3 S1 S4 --seed 42
```

---

## Phase 4 — S2（掠れ）+ S3（インク溜まり）

**目標**: 掠れ・インク溜まりが視覚的に確認できること

| ファイル | 追加内容 |
|---|---|
| `modules/modifiers.py` | S2（掠れ）、S3（インク溜まり）|

**確認コマンド**:
```bash
python main.py --count 2 --modules L2 S1 S2 S3 --seed 42
```

---

## Phase 5 — A1, A2, A3（配置・構造）

**目標**: 1D・2D・放射状の繰り返し構造が確認できること

| ファイル | 追加内容 |
|---|---|
| `modules/arrays.py` | A1（1D array）、A2（2D grid）、A3（放射状）|

**確認コマンド**:
```bash
python main.py --count 3 --modules A1 A2 A3 --seed 42
```

---

## Phase 6 — F1, F2, F3（流れ場）

**目標**: Perlin・解析的・複合の流れ場が確認できること

| ファイル | 追加内容 |
|---|---|
| `modules/flow_fields.py` | F1（Perlin 流れ場）、F2（解析的流れ場）、F3（複合）|

**確認コマンド**:
```bash
python main.py --count 3 --modules F1 F2 F3 --seed 42
```

---

## Phase 7 — P1–P4（パターン）

**目標**: ハッチング・点描パターンが確認できること

| ファイル | 追加内容 |
|---|---|
| `modules/patterns.py` | P1（平行ハッチ）、P2（クロスハッチ）、P3（輪郭ハッチ）、P4（点描）|

**確認コマンド**:
```bash
python main.py --count 3 --modules P1 P2 P3 P4 --seed 42
```

---

## Phase 8 — A4（フラクタル）+ メタデータ + 最終統合

**目標**: 全モジュール混在・メタデータ出力が動作すること

| ファイル | 追加内容 |
|---|---|
| `modules/arrays.py` | A4（フラクタル枝分かれ、ブランチ上限 1000 本）|
| `composer.py` | メタデータ JSON 出力（具体パラメータ値の記録）|

**確認コマンド**:
```bash
python main.py --count 5 --metadata --seed 42
```
