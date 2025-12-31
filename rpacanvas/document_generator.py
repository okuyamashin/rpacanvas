"""ドキュメント生成モジュール"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
from jinja2 import Template
import markdown

from .recorder import ActionRecorder, Action
from .llm_generator import LLMGenerator


class DocumentGenerator:
    """ドキュメント生成クラス"""

    def __init__(self, recorder: ActionRecorder, llm_generator: Optional[LLMGenerator] = None,
                 output_format: str = "markdown", output_dir: str = "docs/generated"):
        """
        Args:
            recorder: 操作記録オブジェクト
            llm_generator: LLM生成器（Noneの場合はテンプレートベース）
            output_format: 出力形式（markdown, html）
            output_dir: 出力ディレクトリ
        """
        self.recorder = recorder
        self.llm_generator = llm_generator
        self.output_format = output_format.lower()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, title: str = "操作マニュアル", include_timestamp: bool = True) -> Path:
        """
        ドキュメントを生成

        Args:
            title: タイトル
            include_timestamp: タイムスタンプを含めるか

        Returns:
            生成されたファイルのパス
        """
        actions = self.recorder.get_actions()

        if self.output_format == "markdown":
            return self._generate_markdown(title, actions, include_timestamp)
        elif self.output_format == "html":
            return self._generate_html(title, actions, include_timestamp)
        else:
            raise ValueError(f"サポートされていない形式: {self.output_format}")

    def _generate_markdown(self, title: str, actions: List[Action],
                          include_timestamp: bool) -> Path:
        """Markdown形式で生成"""
        lines = [f"# {title}\n"]

        if include_timestamp:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            lines.append(f"生成日時: {timestamp}\n")

        lines.append(f"操作ステップ数: {len(actions)}\n\n")
        lines.append("---\n\n")

        for i, action in enumerate(actions, 1):
            lines.append(f"## ステップ {i}: {action.action_type.value}\n\n")

            # 説明文を生成
            if action.description:
                description = action.description
            elif self.llm_generator:
                description = self.llm_generator.generate_description(
                    action.action_type.value,
                    action.parameters,
                    str(action.screenshot_path) if action.screenshot_path else None
                )
            else:
                description = f"{action.action_type.value}操作を実行"

            lines.append(f"{description}\n\n")

            # パラメータ情報
            if action.parameters:
                lines.append("**パラメータ:**\n")
                for key, value in action.parameters.items():
                    lines.append(f"- {key}: {value}\n")
                lines.append("\n")

            # スクリーンショット
            if action.screenshot_path and action.screenshot_path.exists():
                rel_path = action.screenshot_path.relative_to(self.output_dir.parent)
                lines.append(f"![スクリーンショット {i}]({rel_path})\n\n")

            lines.append("---\n\n")

        # ファイルに保存
        filename = f"manual_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.writelines(lines)

        return filepath

    def _generate_html(self, title: str, actions: List[Action],
                      include_timestamp: bool) -> Path:
        """HTML形式で生成"""
        # Markdownを生成してからHTMLに変換
        md_file = self._generate_markdown(title, actions, include_timestamp)

        # Markdownを読み込んでHTMLに変換
        with open(md_file, "r", encoding="utf-8") as f:
            md_content = f.read()

        html_content = markdown.markdown(md_content, extensions=['extra', 'codehilite'])

        # HTMLテンプレートでラップ
        html_template = """<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            color: #333;
        }
        img {
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
            margin: 10px 0;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
        }
        pre {
            background-color: #f4f4f4;
            padding: 10px;
            border-radius: 4px;
            overflow-x: auto;
        }
    </style>
</head>
<body>
{{ content }}
</body>
</html>"""

        template = Template(html_template)
        html_content = template.render(title=title, content=html_content)

        # HTMLファイルを保存
        html_filename = md_file.stem + ".html"
        html_filepath = self.output_dir / html_filename

        with open(html_filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        return html_filepath

