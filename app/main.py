"""
メインエントリポイント（後方互換性のため残存）
実際の処理はcli.pyに移動済み。
"""
from app.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
