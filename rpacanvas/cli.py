"""CLIインターフェース"""

import click
from pathlib import Path
from typing import Optional

from .config import Config
from .recorder import ActionRecorder, ActionType
from .automation import AutomationController
from .screenshot import ScreenshotManager
from .llm_generator import LLMGenerator
from .document_generator import DocumentGenerator


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """RPA Canvas - VSCode拡張の操作説明を自動生成するRPAツール"""
    pass


@cli.command()
@click.option("--config", "-c", type=click.Path(exists=True), help="設定ファイルのパス")
@click.option("--extension", "-e", help="VSCode拡張の名前")
@click.option("--output", "-o", default="screenshots", help="スクリーンショット出力ディレクトリ")
def record(config: Optional[str], extension: Optional[str], output: str):
    """操作を記録する"""
    cfg = Config(config)
    recorder = ActionRecorder()
    automation = AutomationController(
        step_delay=cfg.get("recording.step_delay", 1.0)
    )
    screenshot_mgr = ScreenshotManager(
        output_dir=output,
        format=cfg.get("screenshot.format", "png"),
        quality=cfg.get("screenshot.quality", 90)
    )

    click.echo("操作記録を開始します...")
    click.echo("記録を停止するには Ctrl+C を押してください")
    click.echo("")

    recorder.start_recording()

    try:
        while True:
            click.echo("操作を選択してください:")
            click.echo("  1. クリック")
            click.echo("  2. ダブルクリック")
            click.echo("  3. 右クリック")
            click.echo("  4. テキスト入力")
            click.echo("  5. キー入力")
            click.echo("  6. スクロール")
            click.echo("  7. スクリーンショット")
            click.echo("  8. 待機")
            click.echo("  9. 記録終了")

            choice = click.prompt("選択", type=int)

            if choice == 9:
                break
            elif choice == 1:
                x = click.prompt("X座標", type=int)
                y = click.prompt("Y座標", type=int)
                automation.click(x, y)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.CLICK,
                    f"({x}, {y})をクリック",
                    {"x": x, "y": y},
                    screenshot_path
                )
            elif choice == 2:
                x = click.prompt("X座標", type=int)
                y = click.prompt("Y座標", type=int)
                automation.double_click(x, y)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.DOUBLE_CLICK,
                    f"({x}, {y})をダブルクリック",
                    {"x": x, "y": y},
                    screenshot_path
                )
            elif choice == 3:
                x = click.prompt("X座標", type=int)
                y = click.prompt("Y座標", type=int)
                automation.right_click(x, y)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.RIGHT_CLICK,
                    f"({x}, {y})を右クリック",
                    {"x": x, "y": y},
                    screenshot_path
                )
            elif choice == 4:
                text = click.prompt("入力テキスト")
                automation.type_text(text)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.TYPE,
                    f"「{text}」と入力",
                    {"text": text},
                    screenshot_path
                )
            elif choice == 5:
                key = click.prompt("キー名")
                automation.press_key(key)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.PRESS_KEY,
                    f"「{key}」キーを押す",
                    {"key": key},
                    screenshot_path
                )
            elif choice == 6:
                clicks = click.prompt("スクロール量", type=int)
                automation.scroll(clicks)
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.SCROLL,
                    f"{clicks}回スクロール",
                    {"clicks": clicks},
                    screenshot_path
                )
            elif choice == 7:
                screenshot_path = screenshot_mgr.capture()
                recorder.record_action(
                    ActionType.SCREENSHOT,
                    "スクリーンショットを取得",
                    {},
                    screenshot_path
                )
                click.echo(f"スクリーンショットを保存: {screenshot_path}")
            elif choice == 8:
                seconds = click.prompt("待機時間（秒）", type=float)
                import time
                time.sleep(seconds)
                recorder.record_action(
                    ActionType.WAIT,
                    f"{seconds}秒待機",
                    {"seconds": seconds}
                )

            click.echo("")

    except KeyboardInterrupt:
        click.echo("\n記録を中断しました")

    recorder.stop_recording()

    # 記録をJSONで保存
    output_file = Path(output) / "actions.json"
    recorder.export_json(output_file)
    click.echo(f"\n記録を保存しました: {output_file}")


@cli.command()
@click.option("--config", "-c", type=click.Path(exists=True), help="設定ファイルのパス")
@click.option("--input", "-i", type=click.Path(exists=True), help="記録ファイル（JSON）のパス")
@click.option("--output", "-o", default="docs/generated", help="出力ディレクトリ")
@click.option("--title", "-t", default="操作マニュアル", help="ドキュメントのタイトル")
@click.option("--format", "-f", type=click.Choice(["markdown", "html"]), default="markdown", help="出力形式")
def generate(config: Optional[str], input: Optional[str], output: str, title: str, format: str):
    """記録からドキュメントを生成する"""
    cfg = Config(config)

    # 記録を読み込み
    recorder = ActionRecorder()
    if input:
        import json
        with open(input, "r", encoding="utf-8") as f:
            data = json.load(f)
            for action_data in data.get("actions", []):
                action = Action(
                    action_type=ActionType(action_data["action_type"]),
                    timestamp=action_data["timestamp"],
                    description=action_data["description"],
                    parameters=action_data.get("parameters", {}),
                    screenshot_path=Path(action_data["screenshot_path"]) if action_data.get("screenshot_path") else None,
                    metadata=action_data.get("metadata", {})
                )
                recorder.actions.append(action)

    # LLM生成器を初期化
    llm_config = cfg.get_llm_config()
    llm_generator = None
    if llm_config.get("provider", "none") != "none":
        llm_generator = LLMGenerator(
            provider=llm_config.get("provider", "openai"),
            model=llm_config.get("model", "gpt-4o-mini"),
            temperature=llm_config.get("temperature", 0.7),
            max_tokens=llm_config.get("max_tokens", 500)
        )

    # ドキュメント生成
    doc_generator = DocumentGenerator(
        recorder=recorder,
        llm_generator=llm_generator,
        output_format=format,
        output_dir=output
    )

    click.echo("ドキュメントを生成中...")
    output_file = doc_generator.generate(title=title, include_timestamp=cfg.get("output.include_timestamp", True))
    click.echo(f"ドキュメントを生成しました: {output_file}")


@cli.command()
@click.option("--config", "-c", type=click.Path(exists=True), help="設定ファイルのパス")
def screenshot(config: Optional[str]):
    """スクリーンショットを取得する"""
    cfg = Config(config)
    screenshot_mgr = ScreenshotManager(
        output_dir=cfg.get("screenshot.output_dir", "screenshots"),
        format=cfg.get("screenshot.format", "png"),
        quality=cfg.get("screenshot.quality", 90)
    )

    click.echo("3秒後にスクリーンショットを取得します...")
    import time
    time.sleep(3)

    filepath = screenshot_mgr.capture()
    click.echo(f"スクリーンショットを保存しました: {filepath}")


if __name__ == "__main__":
    cli()

