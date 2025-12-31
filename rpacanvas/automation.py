"""GUI自動化モジュール（クロスプラットフォーム対応）"""

import os
import time
from typing import Optional, Tuple, List
import pyautogui


class AutomationController:
    """GUI自動化コントローラー"""

    def __init__(self, step_delay: float = 1.0):
        """
        Args:
            step_delay: 各操作間のデフォルト待機時間（秒）
        """
        self.step_delay = step_delay
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1

    def click(self, x: Optional[int] = None, y: Optional[int] = None, 
              button: str = "left", clicks: int = 1, delay: Optional[float] = None) -> None:
        """
        クリック操作

        Args:
            x: X座標（Noneの場合は現在のマウス位置）
            y: Y座標（Noneの場合は現在のマウス位置）
            button: ボタン（left, right, middle）
            clicks: クリック回数
            delay: 操作後の待機時間（Noneの場合はstep_delayを使用）
        """
        if x is not None and y is not None:
            pyautogui.click(x, y, button=button, clicks=clicks)
        else:
            pyautogui.click(button=button, clicks=clicks)

        time.sleep(delay if delay is not None else self.step_delay)

    def double_click(self, x: Optional[int] = None, y: Optional[int] = None,
                    delay: Optional[float] = None) -> None:
        """ダブルクリック"""
        self.click(x, y, button="left", clicks=2, delay=delay)

    def right_click(self, x: Optional[int] = None, y: Optional[int] = None,
                    delay: Optional[float] = None) -> None:
        """右クリック"""
        self.click(x, y, button="right", delay=delay)

    def type_text(self, text: str, interval: float = 0.1, delay: Optional[float] = None) -> None:
        """
        テキスト入力

        Args:
            text: 入力するテキスト
            interval: 文字間の入力間隔（秒）
            delay: 操作後の待機時間
        """
        pyautogui.write(text, interval=interval)
        time.sleep(delay if delay is not None else self.step_delay)

    def press_key(self, key: str, delay: Optional[float] = None) -> None:
        """
        キーを押す

        Args:
            key: キー名（例: 'enter', 'tab', 'esc'）
            delay: 操作後の待機時間
        """
        pyautogui.press(key)
        time.sleep(delay if delay is not None else self.step_delay)

    def hotkey(self, *keys: str, delay: Optional[float] = None) -> None:
        """
        ホットキー（複数キーの同時押し）

        Args:
            *keys: キー名（例: 'ctrl', 'c'）
            delay: 操作後の待機時間
        """
        pyautogui.hotkey(*keys)
        time.sleep(delay if delay is not None else self.step_delay)

    def move_mouse(self, x: int, y: int, duration: float = 0.5) -> None:
        """
        マウスを移動

        Args:
            x: 目標X座標
            y: 目標Y座標
            duration: 移動にかける時間（秒）
        """
        pyautogui.moveTo(x, y, duration=duration)

    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None,
              delay: Optional[float] = None) -> None:
        """
        スクロール

        Args:
            clicks: スクロール量（正の値で上、負の値で下）
            x: X座標（Noneの場合は現在位置）
            y: Y座標（Noneの場合は現在位置）
            delay: 操作後の待機時間
        """
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x=x, y=y)
        else:
            pyautogui.scroll(clicks)
        time.sleep(delay if delay is not None else self.step_delay)

    def get_mouse_position(self) -> Tuple[int, int]:
        """現在のマウス位置を取得"""
        return pyautogui.position()

    def get_screen_size(self) -> Tuple[int, int]:
        """画面サイズを取得"""
        return pyautogui.size()

    def locate_on_screen(self, image_path: str, confidence: float = 0.8) -> Optional[Tuple[int, int, int, int]]:
        """
        画面上で画像を検索

        Args:
            image_path: 検索する画像のパス
            confidence: マッチングの信頼度（0-1）

        Returns:
            (left, top, width, height) または None
        """
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                return (location.left, location.top, location.width, location.height)
        except pyautogui.ImageNotFoundException:
            pass
        return None

