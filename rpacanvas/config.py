"""設定管理モジュール"""

import os
import yaml
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv


class Config:
    """設定管理クラス"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Args:
            config_path: 設定ファイルのパス（Noneの場合はデフォルトパスを使用）
        """
        # 環境変数を読み込み
        load_dotenv()

        # 設定ファイルのパスを決定
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.yaml"
        else:
            config_path = Path(config_path)

        # 設定ファイルを読み込み
        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = {}

        # 環境変数からAPIキーを取得
        self._load_env_vars()

    def _load_env_vars(self):
        """環境変数から設定を読み込み"""
        # LLM設定にAPIキーを設定
        if "llm" not in self._config:
            self._config["llm"] = {}

        if "OPENAI_API_KEY" in os.environ:
            self._config["llm"]["openai_api_key"] = os.environ["OPENAI_API_KEY"]
        if "ANTHROPIC_API_KEY" in os.environ:
            self._config["llm"]["anthropic_api_key"] = os.environ["ANTHROPIC_API_KEY"]

    def get(self, key: str, default: Any = None) -> Any:
        """設定値を取得（ドット記法対応）"""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value if value is not None else default

    def get_screenshot_config(self) -> Dict[str, Any]:
        """スクリーンショット設定を取得"""
        return self.get("screenshot", {})

    def get_llm_config(self) -> Dict[str, Any]:
        """LLM設定を取得"""
        return self.get("llm", {})

    def get_output_config(self) -> Dict[str, Any]:
        """出力設定を取得"""
        return self.get("output", {})

    def get_recording_config(self) -> Dict[str, Any]:
        """操作記録設定を取得"""
        return self.get("recording", {})

