"""
Shapefile読み込み・キャッシュ
"""
from __future__ import annotations

from pathlib import Path

import geopandas as gpd


class ShapefileLoader:
    """
    Shapefileを読み込み、GeoDataFrameに変換する。
    キャッシュ機能付きで、同じファイルは再読み込みしない。
    """

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self._cache: dict[str, gpd.GeoDataFrame] = {}

    def load(self, relpath: Path) -> gpd.GeoDataFrame:
        """
        Shapefileを読み込んでGeoDataFrameを返す。
        キャッシュがあればキャッシュを返す。
        """
        key = str(relpath)
        if key not in self._cache:
            shp_path = self.data_dir / relpath
            if not shp_path.exists():
                raise FileNotFoundError(f"Shapefileが見つかりません: {shp_path}")
            gdf = self._load_and_validate(shp_path)
            self._cache[key] = gdf
        return self._cache[key]

    def _load_and_validate(self, shp_path: Path) -> gpd.GeoDataFrame:
        """
        Shapefileを読み込み、CRSの確認とgeometry欠損行の除外を行う。
        """
        gdf = gpd.read_file(shp_path)

        if gdf.empty:
            return gdf

        # CRSが無い場合はエラー
        if gdf.crs is None:
            raise ValueError(f"CRSが不明です（.prjが無い可能性）: {shp_path}")

        # geometryが欠損している行を除外
        gdf = gdf[gdf.geometry.notna()].copy()
        return gdf

    def clear_cache(self):
        """キャッシュをクリア"""
        self._cache.clear()
