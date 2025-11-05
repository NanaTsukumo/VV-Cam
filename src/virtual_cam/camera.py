"""
仮想カメラインターフェース
"""

import logging
from typing import Optional
import numpy as np
import pyvirtualcam

logger = logging.getLogger(__name__)


class VirtualCamera:
    """仮想カメラクラス"""
    
    def __init__(self, width: int = 1280, height: int = 720, fps: int = 30):
        """
        初期化
        
        Args:
            width: 映像幅
            height: 映像高さ
            fps: フレームレート
        """
        self.width = width
        self.height = height
        self.fps = fps
        self.camera: Optional[pyvirtualcam.Camera] = None
        self._started = False
    
    def start(self) -> bool:
        """
        仮想カメラを開始

        Returns:
            成功時True
        """
        # 二重起動の防止
        if self._started:
            logger.warning("仮想カメラは既に起動しています")
            return False

        try:
            # pyvirtualcamを使用して仮想カメラデバイスを初期化
            # OBS Virtual Camera (Windows/macOS) またはv4l2loopback (Linux) を使用
            # RGB形式でフレームを送信する設定
            self.camera = pyvirtualcam.Camera(
                width=self.width,
                height=self.height,
                fps=self.fps,
                fmt=pyvirtualcam.PixelFormat.RGB
            )

            self._started = True
            logger.info(f"仮想カメラを開始しました: {self.camera.device}")
            logger.info(f"解像度: {self.width}x{self.height}, FPS: {self.fps}")
            return True

        except Exception as e:
            logger.error(f"仮想カメラの起動に失敗: {e}")
            logger.error("OBS Virtual Cameraがインストールされているか確認してください")
            return False
    
    def stop(self) -> None:
        """仮想カメラを停止"""
        if not self._started:
            return
        
        try:
            if self.camera:
                self.camera.close()
                self.camera = None
            
            self._started = False
            logger.info("仮想カメラを停止しました")
            
        except Exception as e:
            logger.error(f"仮想カメラの停止に失敗: {e}")
    
    def send_frame(self, frame: np.ndarray) -> bool:
        """
        フレームを送信

        Args:
            frame: RGB形式のnumpy array

        Returns:
            成功時True
        """
        if not self._started or not self.camera:
            return False

        try:
            # フレームの解像度を検証
            # カメラ初期化時の解像度と一致している必要がある
            if frame.shape[0] != self.height or frame.shape[1] != self.width:
                logger.warning(
                    f"フレームサイズが不一致: "
                    f"期待 {self.width}x{self.height}, "
                    f"実際 {frame.shape[1]}x{frame.shape[0]}"
                )
                return False

            # フレームのピクセルフォーマットを検証
            # RGB形式 (高さ × 幅 × 3チャンネル) である必要がある
            if len(frame.shape) != 3 or frame.shape[2] != 3:
                logger.warning(f"フレーム形式が不正: {frame.shape}")
                return False

            # 仮想カメラデバイスにフレームを送信
            # Zoom、Teams等のアプリケーションがこのフレームを受信して表示する
            self.camera.send(frame)
            return True

        except Exception as e:
            logger.error(f"フレームの送信に失敗: {e}")
            return False
    
    def is_running(self) -> bool:
        """仮想カメラが動作中か確認"""
        return self._started
    
    @staticmethod
    def list_backends() -> list:
        """
        利用可能なバックエンドのリストを取得
        
        Returns:
            バックエンド名のリスト
        """
        try:
            return pyvirtualcam.available_backends()
        except Exception as e:
            logger.error(f"バックエンドの取得に失敗: {e}")
            return []
