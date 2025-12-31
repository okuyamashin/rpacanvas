# コントリビューションガイド

RPA Canvasへのコントリビューションを歓迎します！

## 開発環境のセットアップ

1. リポジトリをクローン
```bash
git clone https://github.com/yourusername/rpacanvas.git
cd rpacanvas
```

2. 仮想環境を作成してアクティベート
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 開発用依存関係をインストール
```bash
pip install -r requirements.txt
pip install -e ".[dev]"
```

## コードスタイル

- コードフォーマット: `black`を使用
- リンター: `flake8`を使用

```bash
# フォーマット
black rpacanvas/

# リンター
flake8 rpacanvas/
```

## テスト

```bash
pytest
```

## プルリクエストの作成

1. 新しいブランチを作成
2. 変更をコミット
3. プルリクエストを作成

## イシューの報告

バグ報告や機能要望は、GitHubのイシュートラッカーでお願いします。

