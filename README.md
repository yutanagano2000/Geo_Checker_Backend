# 盛土規制区域判定API

緯度経度から規制区域（宅地造成等工事規制区域、特定盛土等規制区域）を判定するFastAPI アプリケーション。

## 🚀 機能

- 緯度経度座標から規制区域の判定
- 複数都道府県対応（岡山県、広島県、山口県）
- GeoJSON/Shapefile形式のデータに対応
- RESTful API
- Swagger UI（自動ドキュメント生成）

## 📋 必要要件

- Python 3.11以上
- pip

## 🛠️ ローカル開発

### 1. リポジトリのクローン

```bash
git clone https://github.com/your-username/geo_checker.git
cd geo_checker
```

### 2. 仮想環境の作成と有効化

```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 4. サーバーの起動

```bash
# 開発サーバー（ホットリロード有効）
python -m uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. APIドキュメントへアクセス

ブラウザで以下のURLを開く：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- ヘルスチェック: http://localhost:8000/health

## 📡 API使用例

### POST /api/v1/check - 規制区域判定

```bash
curl -X POST "http://localhost:8000/api/v1/check" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 34.6619,
    "longitude": 133.9350,
    "prefecture": "okayama"
  }'
```

**レスポンス例:**

```json
{
  "宅地造成等工事規制区域": false,
  "特定盛土等規制区域": true
}
```

### リクエストパラメータ

| パラメータ | 型 | 必須 | 説明 | 例 |
|----------|------|------|------|-----|
| latitude | float | ✅ | 緯度（-90〜90） | 34.6619 |
| longitude | float | ✅ | 経度（-180〜180） | 133.9350 |
| prefecture | string | ❌ | 都道府県キー | "okayama" (デフォルト) |

### 対応都道府県

| prefecture値 | 都道府県名 |
|-------------|----------|
| okayama | 岡山県 |
| hiroshima | 広島県 |
| yamaguchi | 山口県 |

## 🚢 Renderへのデプロイ

### 前提条件

- GitHubアカウント
- Renderアカウント（無料プランで可）

### デプロイ手順

1. **GitHubにPush**

```bash
git add .
git commit -m "Add render.yaml configuration"
git push origin main
```

2. **Renderでデプロイ**

- [Render Dashboard](https://dashboard.render.com)にログイン
- 「New +」→「Web Service」を選択
- GitHubリポジトリを接続
- `render.yaml`が自動的に検出され、設定が適用されます
- 「Create Web Service」をクリック

3. **デプロイ完了を待つ**

初回デプロイは5-10分程度かかります。

4. **動作確認**

```bash
# RenderのURLで確認（例: https://geo-checker-api.onrender.com）
curl https://your-app.onrender.com/health
```

### 環境変数（オプション）

Renderのダッシュボードで以下の環境変数を設定可能：

| 変数名 | 説明 | デフォルト |
|--------|------|-----------|
| PYTHON_VERSION | Pythonバージョン | 3.11 |

## 📁 プロジェクト構成

```
geo_checker/
├── app/
│   ├── api/              # FastAPIアプリケーション
│   │   └── main.py       # メインアプリケーション
│   ├── application/      # アプリケーション層
│   │   └── use_cases.py  # ユースケース
│   ├── config/           # 設定
│   │   ├── prefectures/  # 都道府県ごとの設定
│   │   └── settings.py   # 設定管理
│   ├── controllers/      # コントローラー（API層）
│   │   ├── regulation.py # 規制区域エンドポイント
│   │   └── schemas.py    # リクエスト/レスポンスモデル
│   ├── core/             # コア（ドメイン層）
│   │   ├── checker.py    # 判定ロジック
│   │   └── models.py     # ドメインモデル
│   └── data/             # データアクセス層
│       └── loader.py     # データローダー
├── data/                 # 地理データ
│   ├── okayama/
│   ├── hiroshima/
│   └── yamaguchi/
├── .gitignore            # Git除外ファイル
├── render.yaml           # Render設定
├── requirements.txt      # Python依存関係
└── README.md             # このファイル
```

## 🏗️ アーキテクチャ

Clean Architectureを採用：

- **Presentation層** (`controllers/`): API エンドポイント、リクエスト/レスポンス
- **Application層** (`application/`): ユースケース、ビジネスフロー
- **Domain層** (`core/`): ビジネスロジック、エンティティ
- **Infrastructure層** (`data/`): データアクセス、外部連携

## 🧪 テスト

```bash
# テストの実行（今後実装予定）
pytest
```

## 📝 ライセンス

MIT License

## 👥 作成者

盛土規制区域判定プロジェクト

## 🔗 関連リンク

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [GeoPandas Documentation](https://geopandas.org/)
- [Render Documentation](https://render.com/docs)
