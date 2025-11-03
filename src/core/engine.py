"""
VV-Cam コアエンジン
キャプチャと仮想カメラを統合管理
"""

import logging
import threading
import time
from typing import Optional
import numpy as np

from src.capture.screen import ScreenCapture
from src.capture.window import WindowCapture
from src.virtual_cam.camera import VirtualCamera
from src.plugins.loader import PluginLoader
from src.core.config import Config

logger = logging.getLogger(__name__)


class CaptureEngine:
    """キャプチャエンジンクラス"""
    
    def __init__(self, config: Config):
        """
        初期化
        
        Args:
            config: 設定オブジェクト
        """
        self.config = config
        self.virtual_camera: Optional[VirtualCamera] = None
        self.capture_source = None
        self.plugin_loader = PluginLoader()
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._frame_callback = None
        
        # プラグインの読み込み
        if config.get('plugins.enabled', True):
            plugin_dir = config.get('plugins.directory', 'plugins')
            self.plugin_loader.load_plugins(plugin_dir)
            logger.info(f"{len(self.plugin_loader.get_plugin_list())}個のプラグインを読み込みました")
    
    def set_screen_capture(self, display_index: int = 0) -> bool:
        """
        画面キャプチャを設定
        
        Args:
            display_index: ディスプレイインデックス
            
        Returns:
            成功時True
        """
        try:
            if self.capture_source:
                self.capture_source.cleanup()
            
            self.capture_source = ScreenCapture(display_index)
            logger.info(f"画面キャプチャを設定しました (ディスプレイ: {display_index})")
            return True
        except Exception as e:
            logger.error(f"画面キャプチャの設定に失敗: {e}")
            return False
    
    def set_window_capture(self, window_title: str) -> bool:
        """
        ウィンドウキャプチャを設定
        
        Args:
            window_title: ウィンドウタイトル
            
        Returns:
            成功時True
        """
        try:
            if self.capture_source:
                self.capture_source.cleanup()
            
            self.capture_source = WindowCapture(window_title)
            logger.info(f"ウィンドウキャプチャを設定しました: {window_title}")
            return True
        except Exception as e:
            logger.error(f"ウィンドウキャプチャの設定に失敗: {e}")
            return False
    
    def set_plugin_capture(self, plugin_name: str) -> bool:
        """
        プラグインキャプチャを設定
        
        Args:
            plugin_name: プラグイン名
            
        Returns:
            成功時True
        """
        try:
            if self.capture_source:
                self.capture_source.cleanup()
            
            plugin = self.plugin_loader.get_plugin(plugin_name)
            if plugin is None:
                logger.error(f"プラグインが見つかりません: {plugin_name}")
                return False
            
            plugin.initialize()
            self.capture_source = plugin
            logger.info(f"プラグインキャプチャを設定しました: {plugin_name}")
            return True
        except Exception as e:
            logger.error(f"プラグインキャプチャの設定に失敗: {e}")
            return False
    
    def start_virtual_camera(self) -> bool:
        """
        仮想カメラを開始
        
        Returns:
            成功時True
        """
        if self._running:
            logger.warning("仮想カメラは既に起動しています")
            return False
        
        if self.capture_source is None:
            logger.error("キャプチャソースが設定されていません")
            return False
        
        try:
            # 仮想カメラの初期化
            width = self.config.get('camera.width', 1280)
            height = self.config.get('camera.height', 720)
            fps = self.config.get('camera.fps', 30)
            
            self.virtual_camera = VirtualCamera(width, height, fps)
            self.virtual_camera.start()
            
            # キャプチャスレッドの開始
            self._running = True
            self._thread = threading.Thread(target=self._capture_loop, daemon=True)
            self._thread.start()
            
            logger.info("仮想カメラを開始しました")
            return True
            
        except Exception as e:
            logger.error(f"仮想カメラの開始に失敗: {e}")
            self._running = False
            return False
    
    def stop_virtual_camera(self) -> None:
        """仮想カメラを停止"""
        if not self._running:
            return
        
        logger.info("仮想カメラを停止中...")
        self._running = False
        
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        
        if self.virtual_camera:
            self.virtual_camera.stop()
            self.virtual_camera = None
        
        logger.info("仮想カメラを停止しました")
    
    def set_frame_callback(self, callback) -> None:
        """
        フレームコールバックを設定
        
        Args:
            callback: フレーム受信時に呼ばれる関数 (引数: numpy array)
        """
        self._frame_callback = callback
    
    def _capture_loop(self) -> None:
        """キャプチャループ (別スレッドで実行)"""
        fps = self.config.get('camera.fps', 30)
        frame_duration = 1.0 / fps
        
        logger.info(f"キャプチャループ開始 (FPS: {fps})")
        
        while self._running:
            start_time = time.time()
            
            try:
                # フレームをキャプチャ
                frame = self.capture_source.capture_frame()
                
                if frame is not None:
                    # リサイズ (必要に応じて)
                    target_width = self.config.get('camera.width', 1280)
                    target_height = self.config.get('camera.height', 720)
                    
                    if frame.shape[1] != target_width or frame.shape[0] != target_height:
                        import cv2
                        frame = cv2.resize(frame, (target_width, target_height))
                    
                    # 仮想カメラに送信
                    if self.virtual_camera:
                        self.virtual_camera.send_frame(frame)
                    
                    # コールバック呼び出し (プレビュー用)
                    if self._frame_callback:
                        self._frame_callback(frame)
                
            except Exception as e:
                logger.error(f"フレームのキャプチャに失敗: {e}")
            
            # FPS調整
            elapsed = time.time() - start_time
            sleep_time = frame_duration - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        logger.info("キャプチャループ終了")
    
    def is_running(self) -> bool:
        """仮想カメラが動作中か確認"""
        return self._running
    
    def get_available_plugins(self) -> list:
        """利用可能なプラグインのリストを取得"""
        return self.plugin_loader.get_plugin_list()
    
    def cleanup(self) -> None:
        """クリーンアップ"""
        self.stop_virtual_camera()
        
        if self.capture_source:
            self.capture_source.cleanup()
            self.capture_source = None
        
        logger.info("エンジンをクリーンアップしました")
