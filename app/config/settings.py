"""
設定管理
- PrefectureConfig: 県ごとの設定
- Settings: 設定を読み込むクラス
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from app.core.models import LayerSpec


@dataclass
class PrefectureConfig:
    """県ごとの設定"""
    name: str
    key: str
    layer_specs: list[LayerSpec]


class Settings:
    """
    設定を読み込むクラス。
    YAMLファイルから県ごとの設定を読み込む。
    """

    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self._prefectures: dict[str, PrefectureConfig] = {}

    def load_prefecture(self, prefecture_key: str) -> PrefectureConfig:
        """
        指定された県の設定を読み込む。
        """
        if prefecture_key not in self._prefectures:
            config_path = self.config_dir / "prefectures" / f"{prefecture_key}.yaml"
            if not config_path.exists():
                raise FileNotFoundError(f"県の設定ファイルが見つかりません: {config_path}")

            with open(config_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)

            layer_specs = [
                LayerSpec(
                    key=layer["key"],
                    label=layer["label"],
                    relpath=Path(layer["relpath"]),
                    prefecture=prefecture_key,
                )
                for layer in data.get("layers", [])
            ]

            self._prefectures[prefecture_key] = PrefectureConfig(
                name=data.get("name", prefecture_key),
                key=prefecture_key,
                layer_specs=layer_specs,
            )

        return self._prefectures[prefecture_key]

    def get_available_prefectures(self) -> list[str]:
        """
        利用可能な県のキー一覧を返す。
        """
        prefectures_dir = self.config_dir / "prefectures"
        if not prefectures_dir.exists():
            return []
        return [p.stem for p in prefectures_dir.glob("*.yaml")]
