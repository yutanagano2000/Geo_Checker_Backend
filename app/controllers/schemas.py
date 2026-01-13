"""
スキーマ = データの形を定義する設計図
Pydanticモデルを使ってリクエスト/レスポンスの形を定義
"""
from pydantic import BaseModel, Field


class CheckRequest(BaseModel):
    """
    判定リクエスト
    
    Attributes:
        latitude: 緯度（-90〜90の範囲）
        longitude: 経度（-180〜180の範囲）
        prefecture: 都道府県（デフォルト："okayama"）
    """
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="緯度",
        example=34.6619
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="経度",
        example=133.9350
    )
    prefecture: str = Field(
        default="okayama",
        description="都道府県",
        example="okayama"
    )


class CheckResponse(BaseModel):
    """
    判定レスポンス
    
    各区域名（日本語）をキーとして、該当するか（True/False）を返す
    
    Example:
        {
            "宅地造成等工事規制区域": false,
            "特定盛土等規制区域": true
        }
    """
    # 動的なキーを許可（区域名が動的に変わるため）
    class Config:
        extra = "allow"
