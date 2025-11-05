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

        # プラグインシステムの初期化処理
        # 設定でプラグインが有効な場合、指定されたディレクトリから全てのプラグインを動的にロード
        # 各プラグインはPluginBaseを継承したクラスとして実装されている必要がある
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
            # 既存のキャプチャソースが存在する場合、リソースを解放してから新しいソースに切り替え
            # これにより、メモリリークやデバイスの重複使用を防ぐ
            if self.capture_source:
                self.capture_source.cleanup()

            # mssライブラリを使用した画面キャプチャオブジェクトを生成
            # display_index 0 = 全画面、1以降 = 各ディスプレイ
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
            # 既存のキャプチャソースのリソース解放
            if self.capture_source:
                self.capture_source.cleanup()

            # プラットフォーム別のウィンドウキャプチャを初期化
            # Windows: win32gui APIを使用してウィンドウハンドルを取得し、PrintWindowでキャプチャ
            # macOS: Quartz APIを使用してウィンドウIDを取得し、CGWindowListCreateImageでキャプチャ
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
            # 既存のキャプチャソースのリソース解放
            if self.capture_source:
                self.capture_source.cleanup()

            # プラグインローダーから指定された名前のプラグインインスタンスを取得
            # プラグインは起動時にpluginsディレクトリから動的にロードされている
            plugin = self.plugin_loader.get_plugin(plugin_name)
            if plugin is None:
                logger.error(f"プラグインが見つかりません: {plugin_name}")
                return False

            # プラグインの初期化処理を実行
            # これによりプラグインは必要なリソース（カメラデバイス、ファイルハンドル等）を確保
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
        # 二重起動を防止するためのチェック
        if self._running:
            logger.warning("仮想カメラは既に起動しています")
            return False

        # キャプチャソースが未設定の場合はエラー
        # ユーザーは事前にset_screen_capture/set_window_capture/set_plugin_captureを呼ぶ必要がある
        if self.capture_source is None:
            logger.error("キャプチャソースが設定されていません")
            return False

        try:
            # 仮想カメラデバイスの初期化
            # pyvirtualcamを使用してOBS Virtual Cameraにアクセス
            # 解像度とFPSは設定ファイルから取得し、カスタマイズ可能
            width = self.config.get('camera.width', 1280)
            height = self.config.get('camera.height', 720)
            fps = self.config.get('camera.fps', 30)

            self.virtual_camera = VirtualCamera(width, height, fps)
            self.virtual_camera.start()

            # 別スレッドでキャプチャループを開始
            # daemon=Trueにより、メインスレッド終了時にこのスレッドも自動終了
            # _capture_loopは指定FPSで連続的にフレームをキャプチャし、仮想カメラに送信する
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
        """
        仮想カメラを停止

        スレッドの安全な終了とリソースの適切な解放を行う
        1. フラグを設定してキャプチャループを停止
        2. スレッドの終了を待機（タイムアウト付き）
        3. 仮想カメラデバイスをクローズ
        """
        if not self._running:
            return

        logger.info("仮想カメラを停止中...")

        # キャプチャループのフラグをFalseに設定
        # これにより_capture_loopのwhileループが終了する
        self._running = False

        # スレッドの終了を最大2秒間待機
        # タイムアウトを設定することで、スレッドがハングした場合でもメインスレッドがブロックされない
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None

        # 仮想カメラデバイスを停止し、リソースを解放
        # pyvirtualcamのカメラインスタンスをクローズして、他のアプリケーションが使用できるようにする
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
        """
        キャプチャループ (別スレッドで実行)

        このメソッドは専用スレッドで実行され、指定されたFPSでフレームを連続キャプチャする
        1. キャプチャソースからフレームを取得
        2. 必要に応じてリサイズ
        3. 仮想カメラデバイスに送信
        4. GUIプレビュー用にコールバックを呼び出し
        5. FPSを維持するためにスリープ時間を計算して待機
        """
        fps = self.config.get('camera.fps', 30)
        frame_duration = 1.0 / fps

        logger.info(f"キャプチャループ開始 (FPS: {fps})")

        while self._running:
            start_time = time.time()

            try:
                # キャプチャソースからフレームを取得
                # ソースはScreenCapture、WindowCapture、またはプラグインのいずれか
                frame = self.capture_source.capture_frame()

                if frame is not None:
                    # フレームのサイズが設定値と異なる場合、cv2でリサイズ
                    # これにより、異なる解像度のソースでも一貫した出力が得られる
                    target_width = self.config.get('camera.width', 1280)
                    target_height = self.config.get('camera.height', 720)

                    if frame.shape[1] != target_width or frame.shape[0] != target_height:
                        import cv2
                        frame = cv2.resize(frame, (target_width, target_height))

                    # 仮想カメラデバイスにフレームを送信
                    # これによりZoom、Teams等のビデオ会議アプリでこのフレームが表示される
                    if self.virtual_camera:
                        self.virtual_camera.send_frame(frame)

                    # GUIプレビュー用のコールバック関数を呼び出し
                    # MainWindowが登録したコールバックにフレームを渡すことでリアルタイムプレビューを実現
                    if self._frame_callback:
                        self._frame_callback(frame)

            except Exception as e:
                logger.error(f"フレームのキャプチャに失敗: {e}")

            # FPS調整のためのスリープ時間計算
            # 処理時間を考慮して、正確なFPSを維持するために必要な待機時間を算出
            # 例: 30FPSの場合、1フレームあたり約33.3ms必要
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
        """
        エンジン全体のクリーンアップ

        アプリケーション終了時に呼ばれ、全てのリソースを適切に解放
        メモリリークやデバイスの解放忘れを防ぐ
        """
        # 仮想カメラが動作中の場合は停止
        self.stop_virtual_camera()

        # キャプチャソースのリソースを解放
        # 画面キャプチャのmssインスタンス、ウィンドウキャプチャのハンドル等
        if self.capture_source:
            self.capture_source.cleanup()
            self.capture_source = None

        logger.info("エンジンをクリーンアップしました")
