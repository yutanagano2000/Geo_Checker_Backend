"""
ユースケース
ビジネスフローの制御を行う
"""
from pathlib import Path

from app.config.settings import Settings
from app.core.checker import RegulationChecker
from app.core.models import Coordinate
from app.data.loader import ShapefileLoader


class CheckRegulationUseCase:
    """
    規制区域判定ユースケース
    
    責任:
    - 設定の読み込み
    - データローダーの管理
    - 判定処理の実行
    - 結果の返却
    """
    
    def __init__(self, config_dir: Path, data_dir: Path):
        """
        初期化
        
        Args:
            config_dir: 設定ファイルのディレクトリ
            data_dir: データファイルのディレクトリ
        """
        self.settings = Settings(config_dir)
        self.loader = ShapefileLoader(data_dir)
    
    def execute(
        self,
        latitude: float,
        longitude: float,
        prefecture: str
    ) -> dict:
        """
        規制区域判定を実行
        
        Args:
            latitude: 緯度
            longitude: 経度
            prefecture: 都道府県キー
        
        Returns:
            判定結果の辞書
        
        Raises:
            FileNotFoundError: 設定やデータファイルが見つからない
            ValueError: 入力値が不正
        """
        # 設定を読み込む
        config = self.settings.load_prefecture(prefecture)
        
        # チェッカーを初期化
        checker = RegulationChecker(self.loader, config.layer_specs)
        
        # 座標エンティティを作成
        coordinate = Coordinate(latitude=latitude, longitude=longitude)
        
        # 判定を実行
        result = checker.check(coordinate)
        
        # 結果を辞書で返す
        return result.to_dict()
