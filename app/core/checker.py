"""
区域判定ロジック
- point_in_layer: 点が区域内にあるか判定
- RegulationChecker: 判定を実行するメインクラス
"""
from __future__ import annotations

from typing import Any

import geopandas as gpd
from shapely.geometry import Point

from app.core.models import CheckResult, Coordinate, LayerResult, LayerSpec
from app.data.loader import ShapefileLoader


def _point_in_crs(coordinate: Coordinate, target_crs) -> Point:
    """
    緯度経度を指定されたCRSに変換したPointを返す。
    """
    s = gpd.GeoSeries(
        [Point(float(coordinate.longitude), float(coordinate.latitude))],
        crs="EPSG:4326",
    ).to_crs(target_crs)
    return s.iloc[0]


def _candidate_rows_by_sindex(gdf: gpd.GeoDataFrame, geom) -> gpd.GeoDataFrame:
    """
    空間インデックスを使って候補を絞り込む。
    """
    try:
        sindex = gdf.sindex
        idx = sindex.query(geom, predicate="intersects")
        return gdf.iloc[idx]
    except Exception:
        return gdf


def point_in_layer(
    gdf: gpd.GeoDataFrame,
    coordinate: Coordinate,
) -> tuple[bool, gpd.GeoDataFrame]:
    """
    座標が区域（ポリゴン）の中にあるか判定。
    境界上も「該当」として扱う（coversを使用）。
    """
    point = _point_in_crs(coordinate, gdf.crs)

    candidates = _candidate_rows_by_sindex(gdf, point)
    if candidates.empty:
        return False, candidates

    mask = candidates.geometry.covers(point)
    matched = candidates[mask]
    return (not matched.empty), matched


def _safe_record(gdf_row: Any) -> dict[str, Any]:
    """
    GeoDataFrameの1行をJSON用dictにする（geometryは除外）。
    """
    d = dict(gdf_row)
    d.pop("geometry", None)
    return d


class RegulationChecker:
    """
    区域判定を実行するメインクラス。
    """

    def __init__(self, loader: ShapefileLoader, layer_specs: list[LayerSpec]):
        self.loader = loader
        self.layer_specs = layer_specs

    def check(self, coordinate: Coordinate) -> CheckResult:
        """
        指定された座標に対して、すべてのレイヤで判定を実行。
        """
        layer_results: dict[str, LayerResult] = {}
        any_hit = False

        for spec in self.layer_specs:
            gdf = self.loader.load(spec.relpath)

            hit, matched = point_in_layer(gdf, coordinate)

            any_hit = any_hit or hit

            example_props = {}
            if hit and len(matched) > 0:
                example_props = _safe_record(matched.iloc[0])

            layer_results[spec.key] = LayerResult(
                key=spec.key,
                label=spec.label,
                hit=hit,
                count=len(matched),
                example_properties=example_props,
            )

        return CheckResult(
            input_coordinate=coordinate,
            layer_results=layer_results,
            any_hit=any_hit,
        )
