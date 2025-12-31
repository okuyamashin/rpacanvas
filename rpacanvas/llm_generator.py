"""LLMを使用した説明文生成モジュール"""

from typing import Optional, Dict, Any
import os


class LLMGenerator:
    """LLM説明文生成クラス"""

    def __init__(self, provider: str = "openai", model: str = "gpt-4o-mini",
                 api_key: Optional[str] = None, temperature: float = 0.7,
                 max_tokens: int = 500):
        """
        Args:
            provider: LLMプロバイダー（openai, anthropic, local, none）
            model: モデル名
            api_key: APIキー
            temperature: 温度パラメータ
            max_tokens: 最大トークン数
        """
        self.provider = provider.lower()
        self.model = model
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens

        # プロバイダーに応じたクライアントを初期化
        self._client = None
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "local":
            self._init_local()

    def _init_openai(self):
        """OpenAIクライアントを初期化"""
        try:
            from openai import OpenAI
            api_key = self.api_key or os.getenv("OPENAI_API_KEY")
            if api_key:
                self._client = OpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("openaiパッケージが必要です: pip install openai")

    def _init_anthropic(self):
        """Anthropicクライアントを初期化"""
        try:
            from anthropic import Anthropic
            api_key = self.api_key or os.getenv("ANTHROPIC_API_KEY")
            if api_key:
                self._client = Anthropic(api_key=api_key)
        except ImportError:
            raise ImportError("anthropicパッケージが必要です: pip install anthropic")

    def _init_local(self):
        """ローカルLLMクライアントを初期化（将来の拡張用）"""
        # ローカルLLMの実装は将来追加可能
        pass

    def generate_description(self, action_type: str, parameters: Dict[str, Any],
                            screenshot_path: Optional[str] = None) -> str:
        """
        操作説明文を生成

        Args:
            action_type: 操作タイプ
            parameters: 操作パラメータ
            screenshot_path: スクリーンショットのパス（オプション）

        Returns:
            生成された説明文
        """
        if self.provider == "none" or self._client is None:
            return self._generate_template_description(action_type, parameters)

        prompt = self._build_prompt(action_type, parameters)

        try:
            if self.provider == "openai":
                return self._generate_openai(prompt)
            elif self.provider == "anthropic":
                return self._generate_anthropic(prompt)
            else:
                return self._generate_template_description(action_type, parameters)
        except Exception as e:
            # エラー時はテンプレートベースの説明を返す
            print(f"LLM生成エラー: {e}")
            return self._generate_template_description(action_type, parameters)

    def _build_prompt(self, action_type: str, parameters: Dict[str, Any]) -> str:
        """プロンプトを構築"""
        prompt = f"""VSCode拡張の操作手順を説明してください。

操作タイプ: {action_type}
パラメータ: {parameters}

簡潔で分かりやすい日本語の説明文を生成してください。"""
        return prompt

    def _generate_openai(self, prompt: str) -> str:
        """OpenAIで生成"""
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "あなたはVSCode拡張の操作マニュアルを作成する専門家です。"},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        return response.choices[0].message.content.strip()

    def _generate_anthropic(self, prompt: str) -> str:
        """Anthropicで生成"""
        message = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text.strip()

    def _generate_template_description(self, action_type: str, parameters: Dict[str, Any]) -> str:
        """テンプレートベースの説明を生成"""
        descriptions = {
            "click": f"({parameters.get('x', '?')}, {parameters.get('y', '?')})をクリック",
            "double_click": f"({parameters.get('x', '?')}, {parameters.get('y', '?')})をダブルクリック",
            "right_click": f"({parameters.get('x', '?')}, {parameters.get('y', '?')})を右クリック",
            "type": f"「{parameters.get('text', '')}」と入力",
            "press_key": f"「{parameters.get('key', '')}」キーを押す",
            "hotkey": f"「{'+'.join(parameters.get('keys', []))}」を押す",
            "scroll": f"{parameters.get('clicks', 0)}回スクロール",
            "wait": f"{parameters.get('seconds', 0)}秒待機",
            "screenshot": "スクリーンショットを取得"
        }
        return descriptions.get(action_type, f"{action_type}操作を実行")

