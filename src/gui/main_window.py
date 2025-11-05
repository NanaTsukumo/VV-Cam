"""
メインウィンドウ
"""

import logging
from typing import Optional
import numpy as np

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QComboBox, QLabel, QGroupBox, QMessageBox,
    QListWidget, QSplitter
)
from PySide6.QtCore import Qt, QTimer, Signal, QThread
from PySide6.QtGui import QImage, QPixmap

from src.core.config import Config
from src.core.engine import CaptureEngine
from src.core.types import CaptureType, CaptureState
from src.capture.screen import ScreenCapture
from src.capture.window import WindowCapture

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """メインウィンドウクラス"""
    
    # シグナル定義
    frame_received = Signal(np.ndarray)
    
    def __init__(self, config: Config):
        """
        初期化
        
        Args:
            config: 設定オブジェクト
        """
        super().__init__()
        
        self.config = config
        self.engine = CaptureEngine(config)
        
        # 状態管理
        self.capture_state = CaptureState.STOPPED
        self.is_processing = False

        # マルチスレッド間の通信設定
        # キャプチャスレッドからメインスレッド（GUI）へのフレーム転送
        # engine側のコールバックは別スレッドから呼ばれるため、Qtシグナルを使用して安全にGUIを更新
        self.engine.set_frame_callback(self._on_frame_received)
        self.frame_received.connect(self._update_preview)
        
        self._setup_ui()
        self._load_sources()
        
        logger.info("メインウィンドウを初期化しました")
    
    def _setup_ui(self) -> None:
        """UIをセットアップ"""
        self.setWindowTitle("VV-Cam - Virtual Video Camera")
        self.resize(
            self.config.get('ui.window_width', 1000),
            self.config.get('ui.window_height', 700)
        )
        
        # 中央ウィジェット
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # メインレイアウト
        main_layout = QHBoxLayout(central_widget)
        
        # スプリッター (左右分割)
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左側: コントロールパネル
        control_panel = self._create_control_panel()
        splitter.addWidget(control_panel)
        
        # 右側: プレビュー
        preview_panel = self._create_preview_panel()
        splitter.addWidget(preview_panel)
        
        # スプリッターの初期サイズ
        splitter.setSizes([300, 700])
    
    def _create_control_panel(self) -> QWidget:
        """コントロールパネルを作成"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # === 入力ソース選択 ===
        source_group = QGroupBox("入力ソース")
        source_layout = QVBoxLayout(source_group)
        
        # ソースタイプ選択
        self.source_type_combo = QComboBox()
        self.source_type_combo.addItems([
            "画面全体",
            "ウィンドウ",
            "プラグイン"
        ])
        self.source_type_combo.currentIndexChanged.connect(self._on_source_type_changed)
        source_layout.addWidget(QLabel("ソースタイプ:"))
        source_layout.addWidget(self.source_type_combo)
        
        # ソース選択
        self.source_combo = QComboBox()
        source_layout.addWidget(QLabel("ソース:"))
        source_layout.addWidget(self.source_combo)
        
        # 適用ボタン
        apply_source_btn = QPushButton("ソースを適用")
        apply_source_btn.clicked.connect(self._on_apply_source)
        source_layout.addWidget(apply_source_btn)
        
        layout.addWidget(source_group)
        
        # === 仮想カメラコントロール ===
        camera_group = QGroupBox("仮想カメラ")
        camera_layout = QVBoxLayout(camera_group)
        
        # ステータス表示
        self.status_label = QLabel("状態: 停止中")
        self.status_label.setStyleSheet("font-weight: bold; padding: 5px;")
        camera_layout.addWidget(self.status_label)
        
        # エラーメッセージ表示
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #ff4444; padding: 5px;")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        camera_layout.addWidget(self.error_label)
        
        # 開始/停止ボタン
        self.start_stop_btn = QPushButton("仮想カメラ開始")
        self.start_stop_btn.clicked.connect(self._on_start_stop_camera)
        self.start_stop_btn.setStyleSheet("""
            QPushButton {
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        camera_layout.addWidget(self.start_stop_btn)
        
        layout.addWidget(camera_group)
        
        # === プラグイン情報 ===
        plugin_group = QGroupBox("プラグイン")
        plugin_layout = QVBoxLayout(plugin_group)
        
        self.plugin_list = QListWidget()
        plugin_layout.addWidget(self.plugin_list)
        
        reload_plugins_btn = QPushButton("プラグイン再読み込み")
        reload_plugins_btn.clicked.connect(self._on_reload_plugins)
        plugin_layout.addWidget(reload_plugins_btn)
        
        layout.addWidget(plugin_group)
        
        # スペーサー
        layout.addStretch()
        
        return panel
    
    def _create_preview_panel(self) -> QWidget:
        """プレビューパネルを作成"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # プレビューラベル
        preview_label = QLabel("プレビュー")
        preview_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(preview_label)
        
        # プレビュー画像
        self.preview_image = QLabel()
        self.preview_image.setAlignment(Qt.AlignCenter)
        self.preview_image.setStyleSheet("""
            QLabel {
                background-color: #000000;
                border: 2px solid #333333;
                color: #666666;
            }
        """)
        self.preview_image.setMinimumSize(640, 360)
        self.preview_image.setText("📹\n\nキャプチャはここに表示されます\n\n入力ソースを選択して「仮想カメラ開始」をクリックしてください")
        layout.addWidget(self.preview_image, 1)
        
        # FPS表示
        self.fps_label = QLabel("FPS: 0")
        layout.addWidget(self.fps_label)
        
        return panel
    
    def _load_sources(self) -> None:
        """利用可能なソースを読み込む"""
        self._on_source_type_changed(0)
        self._update_plugin_list()
    
    def _on_source_type_changed(self, index: int) -> None:
        """
        ソースタイプが変更された時の処理

        ユーザーが選択したソースタイプに応じて、利用可能なソースのリストを更新
        """
        self.source_combo.clear()

        if index == 0:  # 画面全体
            # 接続されているディスプレイの数を取得
            # 一時的にScreenCaptureインスタンスを作成し、情報取得後すぐに解放
            screen_capture = ScreenCapture()
            display_count = screen_capture.get_display_count()
            screen_capture.cleanup()

            # 各ディスプレイをコンボボックスに追加
            for i in range(display_count):
                self.source_combo.addItem(f"ディスプレイ {i + 1}", i + 1)

        elif index == 1:  # ウィンドウ
            # システム上の全てのウィンドウを列挙
            # WindowCapture.get_window_list()はプラットフォーム別の実装を呼び出す
            windows = WindowCapture.get_window_list()
            for window in windows:
                self.source_combo.addItem(window['title'], window)

        elif index == 2:  # プラグイン
            # ロード済みのプラグインリストを取得
            plugins = self.engine.get_available_plugins()
            for plugin_name in plugins:
                self.source_combo.addItem(plugin_name, plugin_name)
    
    def _on_apply_source(self) -> None:
        """ソースを適用"""
        source_type = self.source_type_combo.currentIndex()
        
        try:
            if source_type == 0:  # 画面全体
                display_index = self.source_combo.currentData()
                success = self.engine.set_screen_capture(display_index)
                
            elif source_type == 1:  # ウィンドウ
                window_data = self.source_combo.currentData()
                if window_data:
                    success = self.engine.set_window_capture(window_data['title'])
                else:
                    success = False
                    
            elif source_type == 2:  # プラグイン
                plugin_name = self.source_combo.currentData()
                success = self.engine.set_plugin_capture(plugin_name)
            
            else:
                success = False
            
            if success:
                QMessageBox.information(
                    self,
                    "成功",
                    "入力ソースを適用しました"
                )
            else:
                QMessageBox.warning(
                    self,
                    "エラー",
                    "入力ソースの適用に失敗しました"
                )
                
        except Exception as e:
            logger.error(f"ソース適用エラー: {e}")
            QMessageBox.critical(
                self,
                "エラー",
                f"エラーが発生しました: {str(e)}"
            )
    
    def _on_start_stop_camera(self) -> None:
        """仮想カメラの開始/停止"""
        if not self.engine.is_running():
            # 開始
            self._update_capture_state(CaptureState.STARTING)
            self._disable_controls(True)
            
            success = self.engine.start_virtual_camera()
            
            if success:
                self._update_capture_state(CaptureState.RUNNING)
                self._clear_error()
                self.start_stop_btn.setText("仮想カメラ停止")
                self.start_stop_btn.setStyleSheet("""
                    QPushButton {
                        padding: 10px;
                        font-size: 14px;
                        font-weight: bold;
                        background-color: #ff5555;
                    }
                """)
                self.status_label.setText("状態: 動作中")
                self.status_label.setStyleSheet("font-weight: bold; padding: 5px; color: #00ff00;")
                self.start_stop_btn.setEnabled(True)
            else:
                self._update_capture_state(CaptureState.ERROR)
                self._show_error(
                    "仮想カメラの起動に失敗しました。\n"
                    "OBS Virtual Cameraがインストールされているか確認してください。"
                )
                self._disable_controls(False)
        else:
            # 停止
            self._update_capture_state(CaptureState.STOPPING)
            self.engine.stop_virtual_camera()
            self._update_capture_state(CaptureState.STOPPED)
            self._clear_error()
            self._disable_controls(False)
            
            self.start_stop_btn.setText("仮想カメラ開始")
            self.start_stop_btn.setStyleSheet("""
                QPushButton {
                    padding: 10px;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            self.status_label.setText("状態: 停止中")
            self.status_label.setStyleSheet("font-weight: bold; padding: 5px;")
            
            # プレビューをクリア
            self.preview_image.clear()
            self.preview_image.setText("停止中")
    
    def _on_reload_plugins(self) -> None:
        """プラグインを再読み込み"""
        plugin_dir = self.config.get('plugins.directory', 'plugins')
        count = self.engine.plugin_loader.reload_plugins(plugin_dir)
        
        self._update_plugin_list()
        self._on_source_type_changed(self.source_type_combo.currentIndex())
        
        QMessageBox.information(
            self,
            "プラグイン再読み込み",
            f"{count}個のプラグインを読み込みました"
        )
    
    def _update_plugin_list(self) -> None:
        """プラグインリストを更新"""
        self.plugin_list.clear()
        plugins = self.engine.get_available_plugins()
        
        for plugin_name in plugins:
            self.plugin_list.addItem(f"✓ {plugin_name}")
    
    def _on_frame_received(self, frame: np.ndarray) -> None:
        """
        フレーム受信時のコールバック (別スレッドから呼ばれる)

        Args:
            frame: フレームデータ

        このメソッドはキャプチャスレッドから呼ばれるため、直接GUIを更新してはいけない
        Qtシグナルを使用してメインスレッドに転送する必要がある
        """
        # Qtシグナルを発行してメインスレッドに転送
        # これによりスレッドセーフにGUIを更新できる
        self.frame_received.emit(frame)
    
    def _update_preview(self, frame: np.ndarray) -> None:
        """
        プレビューを更新 (メインスレッドで実行)

        Args:
            frame: フレームデータ

        Qtシグナル経由で呼ばれるため、メインスレッドで実行されることが保証される
        """
        try:
            height, width, _ = frame.shape
            bytes_per_line = 3 * width

            # numpy配列（RGB形式）からQtのQImageオブジェクトに変換
            # QImageはQtで画像を扱うための基本クラス
            q_image = QImage(
                frame.data,
                width,
                height,
                bytes_per_line,
                QImage.Format_RGB888
            )

            # QImageからQPixmapに変換し、プレビューウィジェットのサイズに合わせてスケーリング
            # KeepAspectRatio: アスペクト比を維持
            # SmoothTransformation: 高品質なスケーリング
            pixmap = QPixmap.fromImage(q_image)
            scaled_pixmap = pixmap.scaled(
                self.preview_image.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.preview_image.setPixmap(scaled_pixmap)

        except Exception as e:
            logger.error(f"プレビュー更新エラー: {e}")
    
    def _update_capture_state(self, state: CaptureState) -> None:
        """キャプチャ状態を更新"""
        self.capture_state = state
        logger.info(f"キャプチャ状態: {state.value}")
    
    def _disable_controls(self, disabled: bool) -> None:
        """コントロールの有効/無効を切り替え"""
        self.source_type_combo.setDisabled(disabled)
        self.source_combo.setDisabled(disabled)
    
    def _show_error(self, message: str) -> None:
        """エラーメッセージを表示"""
        self.error_label.setText(f"⚠ {message}")
        self.error_label.show()
        logger.error(message)
    
    def _clear_error(self) -> None:
        """エラーメッセージをクリア"""
        self.error_label.hide()
        self.error_label.setText("")
    
    def closeEvent(self, event) -> None:
        """
        ウィンドウクローズ時の処理

        Qtのウィンドウが閉じられる時に自動的に呼ばれる
        リソースの適切な解放と設定の保存を行う
        """
        logger.info("アプリケーションを終了中...")

        # 仮想カメラが動作中の場合は停止
        # スレッドの安全な終了とデバイスの解放を行う
        if self.engine.is_running():
            self.engine.stop_virtual_camera()

        # エンジンの全リソースをクリーンアップ
        # キャプチャソース、仮想カメラ、プラグイン等の解放
        self.engine.cleanup()

        # 現在のウィンドウサイズを設定に保存
        # 次回起動時に同じサイズでウィンドウを開く
        self.config.set('ui.window_width', self.width())
        self.config.set('ui.window_height', self.height())
        self.config.save()

        # ウィンドウのクローズを許可
        event.accept()
        logger.info("アプリケーションを終了しました")
