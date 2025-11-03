"""
サンプルプラグイン - 単色画面を出力
"""

import numpy as np
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.plugins.plugin_base import PluginBase


class ColorSourcePlugin(PluginBase):
    """単色画面を出力するサンプルプラグイン"""
    
    def __init__(self):
        self.color = [0, 100, 255]  # 青色 (RGB)
        self.width = 1280
        self.height = 720
    
    def get_name(self) -> str:
        return "Color Source (Blue)"
    
    def get_description(self) -> str:
        return "単色(青)の画面を出力するサンプルプラグイン"
    
    def initialize(self) -> bool:
        return True
    
    def capture_frame(self):
        # 単色フレームを生成
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        frame[:, :] = self.color
        return frame
    
    def cleanup(self) -> None:
        pass
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def get_author(self) -> str:
        return "VV-Cam Team"
