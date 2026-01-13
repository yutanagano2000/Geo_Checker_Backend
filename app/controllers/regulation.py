"""
Regulation Controller
規制区域判定のエンドポイント
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path

from app.controllers.schemas import CheckRequest, CheckResponse
from app.application.use_cases import CheckRegulationUseCase

# ルーター作成
router = APIRouter(
    prefix="/api/v1",
    tags=["regulation"]
)

# パス設定
app_dir = Path(__file__).parent.parent
project_root = app_dir.parent
config_dir = app_dir / "config"
data_dir = project_root / "data"

# ユースケースを準備（起動時に1回だけ実行）
check_use_case = CheckRegulationUseCase(config_dir, data_dir)


@router.post(
    "/check",
    response_model=CheckResponse,
    summary="規制区域判定",
    description="指定された座標が宅地造成等工事規制区域・特定盛土等規制区域に該当するか判定します"
)
async def check_regulation(request: CheckRequest):
    """
    規制区域判定
    
    指定された緯度経度が規制区域に該当するか判定します。
    
    Args:
        request: 判定リクエスト（JSON形式）
            - latitude: 緯度
            - longitude: 経度
            - prefecture: 都道府県キー（例："okayama", "hiroshima", "yamaguchi"）
    
    Returns:
        CheckResponse: 判定結果
            - input: 入力座標
            - matched: レイヤーごとの判定結果
    
    Raises:
        HTTPException:
            - 400: 入力値エラー（緯度経度の範囲外など）
            - 404: データが見つからない（指定した都道府県のデータが存在しない）
            - 500: サーバーエラー（予期しないエラー）
    """
    try:
        # ユースケースを実行
        result = check_use_case.execute(
            latitude=request.latitude,
            longitude=request.longitude,
            prefecture=request.prefecture
        )
        
        return CheckResponse(**result)
    
    except FileNotFoundError as e:
        # データファイルや設定ファイルが見つからない
        raise HTTPException(
            status_code=404,
            detail=f"データが見つかりません: {str(e)}"
        )
    
    except ValueError as e:
        # 入力値が不正（緯度経度の範囲外など）
        raise HTTPException(
            status_code=400,
            detail=f"入力値エラー: {str(e)}"
        )
    
    except Exception as e:
        # その他の予期しないエラー
        raise HTTPException(
            status_code=500,
            detail=f"サーバーエラー: {str(e)}"
        )
