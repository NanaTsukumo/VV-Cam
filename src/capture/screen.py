"""
画面キャプチャモジュール
"""

import logging
from typing import Optional
import numpy as np
from mss import mss

logger = logging.getLogger(__name__)


class ScreenCapture:
    """画面キャプチャクラス"""
    
    def __init__(self, display_index: int = 0):
        """
        初期化
        
        Args:
            display_index: ディスプレイインデックス (0 = すべてのディスプレイ)
        """
        self.display_index = display_index
        self.sct = mss()
        
        # ディスプレイ情報を取得
        self.monitors = self.sct.monitors
        logger.info(f"検出されたディスプレイ数: {len(self.monitors) - 1}")
        
        if display_index >= len(self.monitors):
            logger.warning(f"ディスプレイ{display_index}が見つかりません。ディスプレイ1を使用します")
            self.display_index = 1
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        フレームをキャプチャ

        Returns:
            RGB形式のnumpy array、失敗時はNone
        """
        try:
            # mssライブラリを使用して指定ディスプレイのスクリーンショットを取得
            # monitorsリストには [0:全画面, 1:ディスプレイ1, 2:ディスプレイ2, ...] が格納されている
            monitor = self.monitors[self.display_index]
            screenshot = self.sct.grab(monitor)

            # mssが返すスクリーンショットをnumpy配列に変換
            # mssはBGRA形式で返すため、RGB形式に変換する必要がある
            frame = np.array(screenshot)
            frame = frame[:, :, :3]  # アルファチャンネルを削除 (BGRA -> BGR)
            frame = frame[:, :, ::-1]  # チャンネルを反転 (BGR -> RGB)

            return frame

        except IndexError as e:
            logger.error(f"ディスプレイ{self.display_index}にアクセスできません: {e}")
            return None
        except PermissionError as e:
            logger.error(f"画面キャプチャの権限がありません: {e}")
            return None
        except Exception as e:
            logger.error(f"画面キャプチャ中に予期しないエラーが発生しました: {e}")
            return None
    
    def get_display_count(self) -> int:
        """
        ディスプレイ数を取得
        
        Returns:
            ディスプレイ数
        """
        return len(self.monitors) - 1  # monitors[0]は全画面なので-1
    
    def get_display_info(self, display_index: int = None) -> dict:
        """
        ディスプレイ情報を取得
        
        Args:
            display_index: ディスプレイインデックス (Noneの場合は現在のディスプレイ)
            
        Returns:
            ディスプレイ情報の辞書
        """
        if display_index is None:
            display_index = self.display_index
        
        if display_index >= len(self.monitors):
            return {}
        
        monitor = self.monitors[display_index]
        return {
            'index': display_index,
            'left': monitor['left'],
            'top': monitor['top'],
            'width': monitor['width'],
            'height': monitor['height']
        }
    
    def cleanup(self) -> None:
        """クリーンアップ"""
        if self.sct:
            self.sct.close()
            logger.info("画面キャプチャをクリーンアップしました")
