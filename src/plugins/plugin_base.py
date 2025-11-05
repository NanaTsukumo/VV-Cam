"""
プラグインベースクラス
"""

from abc import ABC, abstractmethod
from typing import Optional
import numpy as np


class PluginBase(ABC):
    """プラグインの基底クラス"""
    
    @abstractmethod
    def get_name(self) -> str:
        """
        プラグイン名を取得
        
        Returns:
            プラグイン名
        """
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """
        プラグインの説明を取得
        
        Returns:
            プラグインの説明
        """
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        プラグインを初期化
        
        Returns:
            成功時True
        """
        pass
    
    @abstractmethod
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        フレームをキャプチャ
        
        Returns:
            RGB形式のnumpy array、失敗時はNone
        """
        pass
    
    @abstractmethod
    def cleanup(self) -> None:
        """クリーンアップ処理"""
        pass
    
    def get_version(self) -> str:
        """
        プラグインのバージョンを取得
        
        Returns:
            バージョン文字列
        """
        return "1.0.0"
    
    def get_author(self) -> str:
        """
        プラグインの作者を取得
        
        Returns:
            作者名
        """
        return "Unknown"
    
    def has_settings(self) -> bool:
        """
        プラグインが設定画面を持つか
        
        Returns:
            設定画面を持つ場合True
        """
        return False
    
    def show_settings(self) -> None:
        """設定画面を表示"""
        pass
