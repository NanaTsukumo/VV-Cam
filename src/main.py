#!/usr/bin/env python3
"""
VV-Cam - Virtual Video Camera
メインエントリーポイント
"""

import sys
import logging
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.core.config import Config

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vv-cam.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def main():
    """メインアプリケーション"""
    logger.info("VV-Cam起動中...")

    # アプリケーション設定ファイルの読み込み処理
    # ユーザーのホームディレクトリ配下の.vv-cam/config.jsonから設定を読み込む
    # ファイルが存在しない場合はデフォルト設定を使用し、新規作成する
    config = Config()
    config.load()

    # PySide6を使用したQtアプリケーションの初期化
    # GUIイベントループを管理し、すべてのウィジェットの親となる
    app = QApplication(sys.argv)
    app.setApplicationName("VV-Cam")
    app.setOrganizationName("VV-Cam Project")

    # メインウィンドウの生成と画面表示
    # 設定オブジェクトを渡すことで、ウィンドウサイズやカメラ設定を反映
    window = MainWindow(config)
    window.show()

    logger.info("VV-Cam起動完了")

    # Qtイベントループの開始
    # ユーザーがウィンドウを閉じるまでイベント処理を継続
    # exec()の戻り値をsys.exitに渡すことで、適切な終了コードでプロセスを終了
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
