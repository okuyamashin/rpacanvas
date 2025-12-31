"""一般的なGUIアプリケーションの操作例"""

from rpacanvas import ActionRecorder, AutomationController, ScreenshotManager
from rpacanvas.recorder import ActionType
from rpacanvas.document_generator import DocumentGenerator
from rpacanvas.llm_generator import LLMGenerator
import time


def record_gui_operations():
    """GUIアプリケーションの操作を記録する例"""
    
    # 初期化
    recorder = ActionRecorder()
    automation = AutomationController(step_delay=1.0)
    screenshot_mgr = ScreenshotManager(output_dir="screenshots")
    
    # 記録開始
    recorder.start_recording()
    
    print("操作を開始します。3秒後に記録を開始します...")
    time.sleep(3)
    
    # 例1: クリック操作
    print("クリック操作を記録中...")
    automation.click(500, 300)
    screenshot_path = screenshot_mgr.capture()
    recorder.record_action(
        ActionType.CLICK,
        "メインボタンをクリック",
        {"x": 500, "y": 300},
        screenshot_path
    )
    
    # 例2: テキスト入力
    print("テキスト入力を記録中...")
    automation.type_text("サンプルテキスト")
    screenshot_path = screenshot_mgr.capture()
    recorder.record_action(
        ActionType.TYPE,
        "テキストを入力",
        {"text": "サンプルテキスト"},
        screenshot_path
    )
    
    # 例3: ホットキー
    print("ホットキー操作を記録中...")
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
    
    # 記録をJSONで保存
    recorder.export_json("actions.json")
    print("操作記録を保存しました: actions.json")
    
    # ドキュメントを生成
    print("ドキュメントを生成中...")
    llm_generator = LLMGenerator(provider="none")  # LLMなしでテンプレートベース
    doc_generator = DocumentGenerator(
        recorder=recorder,
        llm_generator=llm_generator,
        output_format="markdown",
        output_dir="docs/generated"
    )
    output_file = doc_generator.generate(title="GUIアプリケーション操作マニュアル")
    print(f"ドキュメントを生成しました: {output_file}")


def record_with_image_matching():
    """画像マッチングを使用した操作例"""
    
    recorder = ActionRecorder()
    automation = AutomationController()
    screenshot_mgr = ScreenshotManager()
    
    recorder.start_recording()
    
    # 画面上で特定の画像を検索
    # 注意: 事前に検索対象の画像ファイル（例: button.png）を用意する必要があります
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
            {
                "x": center_x,
                "y": center_y,
                "image": "button.png",
                "confidence": 0.8
            },
            screenshot_path
        )
        print(f"ボタンを見つけてクリック: ({center_x}, {center_y})")
    else:
        print("ボタンが見つかりませんでした")
    
    recorder.stop_recording()


if __name__ == "__main__":
    # 基本的な操作記録
    record_gui_operations()
    
    # 画像マッチングを使用する場合は以下をコメントアウト
    # record_with_image_matching()

