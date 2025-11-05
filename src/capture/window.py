"""
ウィンドウキャプチャモジュール
"""

import sys
import logging
from typing import Optional, List, Dict
import numpy as np

logger = logging.getLogger(__name__)


if sys.platform == 'win32':
    import win32gui
    import win32ui
    import win32con
    from ctypes import windll
    
    class WindowCapture:
        """Windowsウィンドウキャプチャクラス"""
        
        def __init__(self, window_title: str = None):
            """
            初期化
            
            Args:
                window_title: キャプチャするウィンドウのタイトル
            """
            self.window_title = window_title
            self.hwnd = None
            
            if window_title:
                self._find_window(window_title)
        
        def _find_window(self, title: str) -> bool:
            """
            ウィンドウを検索
            
            Args:
                title: ウィンドウタイトル
                
            Returns:
                見つかった場合True
            """
            self.hwnd = win32gui.FindWindow(None, title)
            if self.hwnd:
                logger.info(f"ウィンドウが見つかりました: {title}")
                return True
            else:
                logger.warning(f"ウィンドウが見つかりません: {title}")
                return False
        
        def capture_frame(self) -> Optional[np.ndarray]:
            """
            フレームをキャプチャ

            Returns:
                RGB形式のnumpy array、失敗時はNone
            """
            if not self.hwnd:
                return None

            try:
                # ウィンドウのサイズと位置を取得
                # GetWindowRectは画面座標系での矩形を返す
                left, top, right, bottom = win32gui.GetWindowRect(self.hwnd)
                width = right - left
                height = bottom - top

                # Windows GDI APIを使用してウィンドウをキャプチャ
                # デバイスコンテキスト（DC）を取得 - 描画先を表すハンドル
                hwnd_dc = win32gui.GetWindowDC(self.hwnd)
                mfc_dc = win32ui.CreateDCFromHandle(hwnd_dc)
                save_dc = mfc_dc.CreateCompatibleDC()

                # ビットマップオブジェクトを作成してキャプチャ内容を格納
                bitmap = win32ui.CreateBitmap()
                bitmap.CreateCompatibleBitmap(mfc_dc, width, height)
                save_dc.SelectObject(bitmap)

                # PrintWindow APIでウィンドウの内容をビットマップにコピー
                # 引数3は描画フラグ（PW_RENDERFULLCONTENT = 3）で、ウィンドウ全体を描画
                result = windll.user32.PrintWindow(self.hwnd, save_dc.GetSafeHdc(), 3)

                # ビットマップデータをバイト列として取得し、numpy配列に変換
                bmpinfo = bitmap.GetInfo()
                bmpstr = bitmap.GetBitmapBits(True)
                frame = np.frombuffer(bmpstr, dtype=np.uint8)
                frame = frame.reshape((height, width, 4))

                # ピクセルフォーマット変換: BGRA -> RGB
                frame = frame[:, :, :3]  # アルファチャンネルを削除
                frame = frame[:, :, ::-1]  # チャンネルを反転 (BGR -> RGB)

                # GDIリソースの解放（メモリリーク防止）
                win32gui.DeleteObject(bitmap.GetHandle())
                save_dc.DeleteDC()
                mfc_dc.DeleteDC()
                win32gui.ReleaseDC(self.hwnd, hwnd_dc)

                # PrintWindowが成功した場合のみフレームを返す
                return frame if result == 1 else None

            except win32ui.error as e:
                logger.error(f"ウィンドウへのアクセスに失敗しました: {e}")
                return None
            except MemoryError as e:
                logger.error(f"メモリ不足でキャプチャできません: {e}")
                return None
            except Exception as e:
                logger.error(f"ウィンドウキャプチャ中に予期しないエラーが発生しました: {e}")
                return None
        
        @staticmethod
        def get_window_list() -> List[Dict[str, str]]:
            """
            利用可能なウィンドウのリストを取得

            Returns:
                ウィンドウ情報のリスト
            """
            windows = []

            # EnumWindowsで全てのトップレベルウィンドウを列挙
            # コールバック関数が各ウィンドウに対して呼ばれる
            def callback(hwnd, extra):
                # 可視ウィンドウのみを対象とする
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    # タイトルが存在するウィンドウのみをリストに追加
                    if title:
                        windows.append({
                            'hwnd': hwnd,
                            'title': title
                        })

            win32gui.EnumWindows(callback, None)
            return windows
        
        def cleanup(self) -> None:
            """クリーンアップ"""
            self.hwnd = None
            logger.info("ウィンドウキャプチャをクリーンアップしました")

elif sys.platform == 'darwin':
    from Quartz import CGWindowListCopyWindowInfo, kCGWindowListOptionOnScreenOnly, kCGNullWindowID
    from Quartz import CGWindowListCreateImage, CGRectNull, kCGWindowImageDefault
    from PIL import Image
    
    class WindowCapture:
        """macOSウィンドウキャプチャクラス"""
        
        def __init__(self, window_title: str = None):
            """
            初期化
            
            Args:
                window_title: キャプチャするウィンドウのタイトル
            """
            self.window_title = window_title
            self.window_id = None
            
            if window_title:
                self._find_window(window_title)
        
        def _find_window(self, title: str) -> bool:
            """
            ウィンドウを検索
            
            Args:
                title: ウィンドウタイトル
                
            Returns:
                見つかった場合True
            """
            window_list = CGWindowListCopyWindowInfo(
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID
            )
            
            for window in window_list:
                window_title = window.get('kCGWindowName', '')
                if title in window_title:
                    self.window_id = window['kCGWindowNumber']
                    logger.info(f"ウィンドウが見つかりました: {title}")
                    return True
            
            logger.warning(f"ウィンドウが見つかりません: {title}")
            return False
        
        def capture_frame(self) -> Optional[np.ndarray]:
            """
            フレームをキャプチャ

            Returns:
                RGB形式のnumpy array、失敗時はNone
            """
            if not self.window_id:
                return None

            try:
                # macOS Quartz APIを使用してウィンドウをキャプチャ
                # CGWindowListCreateImageでウィンドウIDからCGImageを生成
                # CGRectNull = ウィンドウ全体、kCGWindowImageDefault = 標準の描画オプション
                image_ref = CGWindowListCreateImage(
                    CGRectNull,
                    kCGWindowListOptionOnScreenOnly,
                    self.window_id,
                    kCGWindowImageDefault
                )

                if not image_ref:
                    return None

                # Core GraphicsのCGImageからPILイメージに変換
                # PILを経由することで、numpy配列への変換が容易になる
                pil_image = Image.frombytes(
                    'RGB',
                    (image_ref.width, image_ref.height),
                    image_ref
                )

                # PILイメージをnumpy配列（RGB形式）に変換
                frame = np.array(pil_image)

                return frame

            except AttributeError as e:
                logger.error(f"ウィンドウIDが無効です: {e}")
                return None
            except ValueError as e:
                logger.error(f"画像変換に失敗しました: {e}")
                return None
            except Exception as e:
                logger.error(f"ウィンドウキャプチャ中に予期しないエラーが発生しました: {e}")
                return None
        
        @staticmethod
        def get_window_list() -> List[Dict[str, str]]:
            """
            利用可能なウィンドウのリストを取得
            
            Returns:
                ウィンドウ情報のリスト
            """
            windows = []
            window_list = CGWindowListCopyWindowInfo(
                kCGWindowListOptionOnScreenOnly,
                kCGNullWindowID
            )
            
            for window in window_list:
                title = window.get('kCGWindowName', '')
                if title:
                    windows.append({
                        'window_id': window['kCGWindowNumber'],
                        'title': title
                    })
            
            return windows
        
        def cleanup(self) -> None:
            """クリーンアップ"""
            self.window_id = None
            logger.info("ウィンドウキャプチャをクリーンアップしました")

else:
    # Linux等の他のプラットフォーム用のスタブ
    class WindowCapture:
        def __init__(self, window_title: str = None):
            logger.warning(f"ウィンドウキャプチャは{sys.platform}ではサポートされていません")
        
        def capture_frame(self) -> Optional[np.ndarray]:
            return None
        
        @staticmethod
        def get_window_list() -> List[Dict[str, str]]:
            return []
        
        def cleanup(self) -> None:
            pass
