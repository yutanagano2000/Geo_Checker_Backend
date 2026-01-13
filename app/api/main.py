"""
FastAPI メインアプリケーション
全てのエンドポイントを統合
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import regulation

# FastAPIアプリを作成
app = FastAPI(
    title="盛土規制区域判定API",
    description="緯度経度から規制区域を判定するAPI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS設定（フロントエンドから呼び出せるようにする）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では特定のオリジンに限定してください
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# コントローラー（ルーター）を登録
app.include_router(regulation.router)


@app.get("/", tags=["root"])
async def root():
    """
    ルートエンドポイント
    
    Returns:
        API情報
    """
    return {
        "message": "盛土規制区域判定API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """
    ヘルスチェック
    
    Returns:
        サーバーのステータス
    """
    return {"status": "healthy"}


# 直接実行する場合
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
