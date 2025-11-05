"""
設定管理モジュール
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict

logger = logging.getLogger(__name__)


class Config:
    """アプリケーション設定管理クラス"""
    
    DEFAULT_CONFIG = {
        'camera': {
            'width': 1280,
            'height': 720,
            'fps': 30,
            'backend': 'obs'  # obs, unitycapture
        },
        'capture': {
            'display_index': 0,
            'window_title': None
        },
        'plugins': {
            'enabled': True,
            'directory': 'plugins'
        },
        'ui': {
            'theme': 'light',
            'window_width': 800,
            'window_height': 600
        }
    }
    
    def __init__(self, config_path: Path = None):
        """
        初期化
        
        Args:
            config_path: 設定ファイルのパス
        """
        if config_path is None:
            self.config_path = Path.home() / '.vv-cam' / 'config.json'
        else:
            self.config_path = config_path
            
        self.config: Dict[str, Any] = self.DEFAULT_CONFIG.copy()
        
    def load(self) -> bool:
        """
        設定ファイルを読み込む

        Returns:
            読み込み成功時True
        """
        try:
            # 設定ファイルの存在チェック
            if self.config_path.exists():
                # JSONファイルから設定を読み込み
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # デフォルト設定と読み込んだ設定を再帰的にマージ
                    # これにより、設定ファイルに存在しないキーはデフォルト値が使用される
                    self._merge_config(self.config, loaded_config)
                logger.info(f"設定ファイルを読み込みました: {self.config_path}")
                return True
            else:
                # 設定ファイルが存在しない場合、デフォルト設定を使用
                logger.info("設定ファイルが存在しないため、デフォルト設定を使用します")
                # デフォルト設定をファイルに保存して、次回起動時に使用できるようにする
                self.save()
                return False
        except Exception as e:
            logger.error(f"設定ファイルの読み込みに失敗: {e}")
            return False
    
    def save(self) -> bool:
        """
        設定ファイルを保存
        
        Returns:
            保存成功時True
        """
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"設定ファイルを保存しました: {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"設定ファイルの保存に失敗: {e}")
            return False
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        設定値を取得

        Args:
            key_path: ドット区切りのキーパス (例: 'camera.width')
            default: デフォルト値

        Returns:
            設定値
        """
        # ドット区切りのパスを分割して、ネストされた辞書を順に辿る
        # 例: 'camera.width' -> ['camera', 'width']
        keys = key_path.split('.')
        value = self.config

        # 各キーを順に辿り、対応する値を取得
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                # キーが存在しない場合はデフォルト値を返す
                return default

        return value
    
    def set(self, key_path: str, value: Any) -> None:
        """
        設定値を設定
        
        Args:
            key_path: ドット区切りのキーパス
            value: 設定する値
        """
        keys = key_path.split('.')
        config = self.config
        
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
            
        config[keys[-1]] = value
    
    def _merge_config(self, base: Dict, override: Dict) -> None:
        """
        設定を再帰的にマージ

        Args:
            base: ベース設定
            override: 上書き設定

        ネストされた辞書を深くマージする処理
        両方が辞書の場合は再帰的にマージし、そうでない場合は上書き
        これにより、部分的な設定ファイルでも正しく動作する
        """
        for key, value in override.items():
            # 両方が辞書の場合は再帰的にマージ
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                # それ以外の場合は単純に上書き
                base[key] = value
