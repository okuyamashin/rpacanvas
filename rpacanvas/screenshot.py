"""スクリーンショット取得モジュール（クロスプラットフォーム対応）"""

import os
import time
from pathlib import Path
from typing import Optional
from PIL import Image
import pyautogui


class ScreenshotManager:
    """スクリーンショット管理クラス"""

    def __init__(self, output_dir: str = "screenshots", format: str = "png", quality: int = 90):
        """
        Args:
            output_dir: 出力ディレクトリ
            format: 画像フォーマット（png, jpg）
            quality: 品質（jpgの場合、1-100）
        """
        self.output_dir = Path(output_dir)
        self.format = format.lower()
        self.quality = quality

        # 出力ディレクトリを作成
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # PyAutoGUIの設定
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

    def capture(self, filename: Optional[str] = None, delay: float = 0.5) -> Path:
        """
        スクリーンショットを取得

        Args:
            filename: ファイル名（Noneの場合はタイムスタンプを使用）
            delay: 撮影前の待機時間（秒）

        Returns:
            保存されたファイルのパス
        """
        # 待機
        if delay > 0:
            time.sleep(delay)

        # ファイル名を決定
        if filename is None:
            timestamp = int(time.time() * 1000)
            filename = f"screenshot_{timestamp}.{self.format}"
        elif not filename.endswith(f".{self.format}"):
            filename = f"{filename}.{self.format}"

        filepath = self.output_dir / filename

        # スクリーンショットを取得
        screenshot = pyautogui.screenshot()

        # 保存
        if self.format == "jpg" or self.format == "jpeg":
            screenshot.save(filepath, "JPEG", quality=self.quality)
        else:
            screenshot.save(filepath, "PNG")

        return filepath

    def capture_region(self, x: int, y: int, width: int, height: int, 
                      filename: Optional[str] = None) -> Path:
        """
        画面の特定領域をキャプチャ

        Args:
            x: 左上のX座標
            y: 左上のY座標
            width: 幅
            height: 高さ
            filename: ファイル名

        Returns:
            保存されたファイルのパス
        """
        if filename is None:
            timestamp = int(time.time() * 1000)
            filename = f"region_{timestamp}.{self.format}"
        elif not filename.endswith(f".{self.format}"):
            filename = f"{filename}.{self.format}"

        filepath = self.output_dir / filename

        # 領域をキャプチャ
        screenshot = pyautogui.screenshot(region=(x, y, width, height))

        # 保存
        if self.format == "jpg" or self.format == "jpeg":
            screenshot.save(filepath, "JPEG", quality=self.quality)
        else:
            screenshot.save(filepath, "PNG")

        return filepath

