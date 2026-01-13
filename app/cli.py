"""
CLI層（コマンドラインインターフェース）
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.config.settings import Settings
from app.core.checker import RegulationChecker
from app.core.models import Coordinate
from app.data.loader import ShapefileLoader


def get_default_paths() -> tuple[Path, Path]:
    """
    デフォルトのパスを取得。
    """
    app_dir = Path(__file__).parent
    project_root = app_dir.parent
    config_dir = app_dir / "config"
    data_dir = project_root / "data"
    return config_dir, data_dir


def run(
    latitude: float,
    longitude: float,
    *,
    prefecture: str,
    radius_m: float,
    as_json: bool,
    config_dir: Path,
    data_dir: Path,
) -> int:
    """
    判定を実行し、結果を出力する。
    """
    try:
        # 設定を読み込む
        settings = Settings(config_dir)
        config = settings.load_prefecture(prefecture)

        # データローダーとチェッカーを初期化
        loader = ShapefileLoader(data_dir)
        checker = RegulationChecker(loader, config.layer_specs)

        # 座標を作成
        coordinate = Coordinate(latitude=latitude, longitude=longitude)

        # 判定を実行
        result = checker.check(coordinate, radius_m=radius_m)

        # 結果を出力
        if as_json:
            print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
        else:
            print(result.to_text())

        return 0 if result.any_hit else 2

    except FileNotFoundError as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    """
    CLIのエントリポイント。
    """
    # Windowsコンソール等での文字化け対策
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

    config_dir, data_dir = get_default_paths()

    # 利用可能な県を取得
    settings = Settings(config_dir)
    available_prefectures = settings.get_available_prefectures()
    prefectures_help = f"県を指定（利用可能: {', '.join(available_prefectures) or 'なし'}）"

    p = argparse.ArgumentParser(
        description="指定した緯度経度が、宅地造成等工事規制区域 / 特定盛土等規制区域に該当するか判定します。",
    )
    p.add_argument("latitude", type=float, help="緯度（例: 34.6619）")
    p.add_argument("longitude", type=float, help="経度（例: 133.9350）")
    p.add_argument(
        "--prefecture",
        "-p",
        type=str,
        default="okayama",
        help=prefectures_help,
    )
    p.add_argument(
        "--data-dir",
        type=Path,
        default=data_dir,
        help="Shapefileを格納している data ディレクトリ",
    )
    p.add_argument("--json", action="store_true", help="JSON形式で出力")
    p.add_argument(
        "--radius-m",
        type=float,
        default=500.0,
        help="半径(m)以内の近傍判定（デフォルト: 500）",
    )

    args = p.parse_args(argv)

    # 緯度経度の妥当性チェック
    if not (-90.0 <= args.latitude <= 90.0):
        print("エラー: 緯度は -90〜90 の範囲で指定してください", file=sys.stderr)
        return 1
    if not (-180.0 <= args.longitude <= 180.0):
        print("エラー: 経度は -180〜180 の範囲で指定してください", file=sys.stderr)
        return 1

    return run(
        args.latitude,
        args.longitude,
        prefecture=args.prefecture,
        radius_m=args.radius_m,
        as_json=args.json,
        config_dir=config_dir,
        data_dir=args.data_dir,
    )


if __name__ == "__main__":
    raise SystemExit(main())
