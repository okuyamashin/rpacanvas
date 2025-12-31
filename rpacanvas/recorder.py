"""操作記録モジュール"""

import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from pathlib import Path
from enum import Enum


class ActionType(Enum):
    """操作タイプ"""
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    TYPE = "type"
    PRESS_KEY = "press_key"
    HOTKEY = "hotkey"
    SCROLL = "scroll"
    WAIT = "wait"
    SCREENSHOT = "screenshot"


@dataclass
class Action:
    """操作アクション"""

    action_type: ActionType
    timestamp: float
    description: str = ""
    parameters: Dict[str, Any] = field(default_factory=dict)
    screenshot_path: Optional[Path] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ActionRecorder:
    """操作記録クラス"""

    def __init__(self):
        self.actions: List[Action] = []
        self.start_time: Optional[float] = None
        self.recording: bool = False

    def start_recording(self):
        """記録を開始"""
        self.actions.clear()
        self.start_time = time.time()
        self.recording = True

    def stop_recording(self):
        """記録を停止"""
        self.recording = False

    def record_action(self, action_type: ActionType, description: str = "",
                     parameters: Optional[Dict[str, Any]] = None,
                     screenshot_path: Optional[Path] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> Action:
        """
        操作を記録

        Args:
            action_type: 操作タイプ
            description: 説明文
            parameters: パラメータ
            screenshot_path: スクリーンショットのパス
            metadata: メタデータ

        Returns:
            記録されたActionオブジェクト
        """
        if not self.recording:
            self.start_recording()

        timestamp = time.time() - (self.start_time or 0)

        action = Action(
            action_type=action_type,
            timestamp=timestamp,
            description=description,
            parameters=parameters or {},
            screenshot_path=screenshot_path,
            metadata=metadata or {}
        )

        self.actions.append(action)
        return action

    def get_actions(self) -> List[Action]:
        """記録された操作のリストを取得"""
        return self.actions.copy()

    def clear(self):
        """記録をクリア"""
        self.actions.clear()
        self.start_time = None
        self.recording = False

    def export_json(self, filepath: Path) -> None:
        """JSON形式でエクスポート"""
        import json

        data = {
            "actions": [
                {
                    "action_type": action.action_type.value,
                    "timestamp": action.timestamp,
                    "description": action.description,
                    "parameters": action.parameters,
                    "screenshot_path": str(action.screenshot_path) if action.screenshot_path else None,
                    "metadata": action.metadata
                }
                for action in self.actions
            ]
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

