"""
データモデル定義
- Coordinate: 座標（緯度経度）
- LayerSpec: レイヤ仕様（Shapefileの設定）
- CheckResult: 判定結果
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Coordinate:
    """緯度経度座標"""
    latitude: float
    longitude: float

    def __post_init__(self):
        if not (-90.0 <= self.latitude <= 90.0):
            raise ValueError(f"緯度は -90〜90 の範囲で指定してください: {self.latitude}")
        if not (-180.0 <= self.longitude <= 180.0):
            raise ValueError(f"経度は -180〜180 の範囲で指定してください: {self.longitude}")


@dataclass(frozen=True)
class LayerSpec:
    """レイヤ仕様（Shapefileの設定）"""
    key: str
    label: str
    relpath: Path
    prefecture: str = ""


@dataclass
class LayerResult:
    """レイヤごとの判定結果"""
    key: str
    label: str
    hit: bool
    count: int
    example_properties: dict[str, Any] = field(default_factory=dict)


@dataclass
class CheckResult:
    """判定結果全体"""
    input_coordinate: Coordinate
    layer_results: dict[str, LayerResult]
    any_hit: bool

    def to_dict(self) -> dict[str, bool]:
        """
        JSON用のdict変換（シンプル版）
        
        区域名（日本語）をキーとして、該当するか（True/False）を返す
        
        Returns:
            {"宅地造成等工事規制区域": False, "特定盛土等規制区域": True}
        """
        return {
            lr.label: lr.hit
            for lr in self.layer_results.values()
        }

    def to_text(self) -> str:
        """テキスト出力用"""
        lines = []
        for key, lr in self.layer_results.items():
            lines.append(f"- {lr.label}: {'該当あり' if lr.hit else '該当なし'}")
        return "\n".join(lines)
