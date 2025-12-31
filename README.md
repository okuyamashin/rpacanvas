# RPA Canvas

GUIアプリケーションの操作説明を自動生成するRPAツール

## 概要

RPA Canvasは、GUIアプリケーション（VSCode拡張、デスクトップアプリなど）の操作手順を自動的に記録し、スクリーンショットと説明文を含む操作マニュアルを生成するツールです。

**対応アプリケーション:**
- ✅ VSCode拡張機能
- ✅ 一般的なデスクトップアプリケーション（macOS/Windows）
- ✅ ネイティブGUIアプリケーション
- ⚠️ ブラウザアプリケーション（Playwright等の専用ツールを推奨）

## 機能

- ✅ GUIアプリケーションの操作を自動記録（座標ベース、画像マッチング対応）
- ✅ 各操作ステップでスクリーンショットを自動取得
- ✅ 操作説明文の自動生成（LLM対応）
- ✅ Markdown/HTML形式でのドキュメント生成
- ✅ macOS/Windows対応（クロスプラットフォーム）
- ✅ 画像マッチングによる要素検出（`locate_on_screen`）

## インストール

### 必要な環境

- Python 3.8以上
- macOS または Windows

### セットアップ

```bash
# リポジトリをクローン
git clone https://github.com/yourusername/rpacanvas.git
cd rpacanvas

# 仮想環境を作成（推奨）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係をインストール
pip install -r requirements.txt

# 設定ファイルを作成
cp config.example.yaml config.yaml
```

## 使い方

### インストール（PyPI経由）

```bash
pip install rpacanvas
```

### 基本的な使い方

#### 1. 操作記録

対話型で操作を記録します：

```bash
rpacanvas record
```

または、設定ファイルを指定：

```bash
rpacanvas record --config config.yaml --output screenshots/
```

記録中は、以下の操作が可能です：
- クリック操作
- ダブルクリック
- 右クリック
- テキスト入力
- キー入力
- スクロール
- スクリーンショット取得
- 待機

#### 2. ドキュメント生成

記録した操作からマニュアルを生成：

```bash
rpacanvas generate --input screenshots/actions.json --output docs/ --format markdown
```

HTML形式で生成：

```bash
rpacanvas generate --input screenshots/actions.json --output docs/ --format html --title "VSCode拡張操作マニュアル"
```

#### 3. スクリーンショット取得

単独でスクリーンショットを取得：

```bash
rpacanvas screenshot
```

### 設定

`config.yaml`で各種設定が可能です：

```yaml
# スクリーンショット設定
screenshot:
  format: png  # png, jpg
  quality: 90
  delay: 0.5  # 操作後の待機時間（秒）
  output_dir: screenshots

# LLM設定（説明文生成用）
llm:
  provider: openai  # openai, anthropic, local, none
  model: gpt-4o-mini
  temperature: 0.7
  max_tokens: 500

# 出力設定
output:
  format: markdown  # markdown, html
  output_dir: docs/generated
  include_timestamp: true

# 操作記録設定
recording:
  auto_screenshot: true
  step_delay: 1.0  # 各ステップ間の待機時間（秒）
```

### 環境変数

`.env`ファイルまたは環境変数でAPIキーを設定：

```bash
# .env ファイル
OPENAI_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_api_key_here
```

### 使用例

#### Pythonスクリプトから使用（一般的なGUIアプリケーション）

```python
from rpacanvas import ActionRecorder, AutomationController, ScreenshotManager
from rpacanvas.recorder import ActionType

# 初期化
recorder = ActionRecorder()
automation = AutomationController()
screenshot_mgr = ScreenshotManager()

# 記録開始
recorder.start_recording()

# 例: テキストエディタの操作
# 1. アプリケーションを開く（手動または自動）
# 2. メニューをクリック
automation.click(100, 200)
screenshot_path = screenshot_mgr.capture()
recorder.record_action(
    ActionType.CLICK,
    "ファイルメニューをクリック",
    {"x": 100, "y": 200},
    screenshot_path
)

# 3. テキストを入力
automation.type_text("Hello, World!")
screenshot_path = screenshot_mgr.capture()
recorder.record_action(
    ActionType.TYPE,
    "テキストを入力",
    {"text": "Hello, World!"},
    screenshot_path
)

# 4. ホットキーを使用
automation.hotkey("cmd", "s")  # macOS: Cmd+S, Windows: Ctrl+S
screenshot_path = screenshot_mgr.capture()
recorder.record_action(
    ActionType.HOTKEY,
    "保存",
    {"keys": ["cmd", "s"]},
    screenshot_path
)

# 記録終了
recorder.stop_recording()

# ドキュメントを生成
from rpacanvas.document_generator import DocumentGenerator
from rpacanvas.llm_generator import LLMGenerator

llm_generator = LLMGenerator(provider="openai")
doc_generator = DocumentGenerator(
    recorder=recorder,
    llm_generator=llm_generator,
    output_format="markdown"
)
doc_generator.generate(title="アプリケーション操作マニュアル")
```

#### 画像マッチングを使用した操作（より堅牢）

```python
# 画面上で特定の画像を検索してクリック
button_location = automation.locate_on_screen("button.png", confidence=0.8)
if button_location:
    x, y, width, height = button_location
    center_x = x + width // 2
    center_y = y + height // 2
    automation.click(center_x, center_y)
    screenshot_path = screenshot_mgr.capture()
    recorder.record_action(
        ActionType.CLICK,
        "ボタンをクリック（画像マッチング）",
        {"x": center_x, "y": center_y, "image": "button.png"},
        screenshot_path
    )
```

## アーキテクチャ

```
rpacanvas/
├── config.py          # 設定管理
├── automation.py      # GUI自動化（クロスプラットフォーム）
├── screenshot.py     # スクリーンショット取得
├── recorder.py       # 操作記録
├── llm_generator.py  # LLM説明文生成
├── document_generator.py  # ドキュメント生成
└── cli.py            # CLIインターフェース
```

## 対応アプリケーション

### ✅ 対応しているアプリケーション

- **デスクトップアプリケーション**: macOS/Windowsのネイティブアプリ
- **VSCode拡張**: VSCode内の拡張機能UI
- **テキストエディタ**: 一般的なテキストエディタ（VSCode、Sublime Text等）
- **IDE**: IntelliJ IDEA、Eclipse等（座標ベースの操作）
- **その他GUIアプリ**: 座標ベースで操作できるアプリケーション全般

### ⚠️ 制限事項

- **ブラウザアプリケーション**: ブラウザの自動化にはPlaywrightやSelenium等の専用ツールを推奨
- **動的UI**: レイアウトが頻繁に変わるアプリケーションは画像マッチング機能の活用を推奨
- **権限**: macOSでは「画面収録」と「アクセシビリティ」の権限が必要

### 💡 使い方のヒント

- **座標ベース**: 画面座標を指定して操作（シンプルだが画面サイズに依存）
- **画像マッチング**: `locate_on_screen()`を使用して画面上の要素を検出（より堅牢）
- **組み合わせ**: 座標と画像マッチングを組み合わせて使用

詳細な使用例は `examples/` ディレクトリを参照してください。

## ライセンス

MIT License

## トラブルシューティング

### macOSでの権限エラー

macOSでは、スクリーンショットやGUI操作にアクセス権限が必要です：
1. システム環境設定 > セキュリティとプライバシー > プライバシー
2. 「画面収録」と「アクセシビリティ」にターミナル/IDEを追加

### Windowsでのエラー

Windowsでは、管理者権限が必要な場合があります。

## 開発

開発に参加したい場合は、[CONTRIBUTING.md](CONTRIBUTING.md)を参照してください。

## ライセンス

MIT License - 詳細は[LICENSE](LICENSE)を参照してください。

## コントリビューション

プルリクエストを歓迎します。大きな変更の場合は、まずイシューを開いて変更内容を議論してください。

詳細は[CONTRIBUTING.md](CONTRIBUTING.md)を参照してください。

## 作者

RPA Canvas Contributors

