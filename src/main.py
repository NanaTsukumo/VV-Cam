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
    
    # 設定の読み込み
    config = Config()
    config.load()
    
    # Qtアプリケーションの作成
    app = QApplication(sys.argv)
    app.setApplicationName("VV-Cam")
    app.setOrganizationName("VV-Cam Project")
    
    # メインウィンドウの作成と表示
    window = MainWindow(config)
    window.show()
    
    logger.info("VV-Cam起動完了")
    
    # アプリケーションの実行
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
