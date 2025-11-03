"""
プラグインローダー
"""

import sys
import logging
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional

from src.plugins.plugin_base import PluginBase

logger = logging.getLogger(__name__)


class PluginLoader:
    """プラグインローダークラス"""
    
    def __init__(self):
        """初期化"""
        self.plugins: Dict[str, PluginBase] = {}
    
    def load_plugins(self, plugin_dir: str) -> int:
        """
        プラグインディレクトリからプラグインを読み込む
        
        Args:
            plugin_dir: プラグインディレクトリのパス
            
        Returns:
            読み込まれたプラグイン数
        """
        plugin_path = Path(plugin_dir)
        
        if not plugin_path.exists():
            logger.info(f"プラグインディレクトリが存在しません: {plugin_dir}")
            plugin_path.mkdir(parents=True, exist_ok=True)
            self._create_example_plugin(plugin_path)
            return 0
        
        loaded_count = 0
        
        # .pyファイルを検索
        for py_file in plugin_path.glob('*.py'):
            if py_file.name.startswith('_'):
                continue
            
            try:
                plugin = self._load_plugin_file(py_file)
                if plugin:
                    plugin_name = plugin.get_name()
                    self.plugins[plugin_name] = plugin
                    loaded_count += 1
                    logger.info(f"プラグインを読み込みました: {plugin_name}")
                    
            except Exception as e:
                logger.error(f"プラグインの読み込みに失敗 ({py_file.name}): {e}")
        
        return loaded_count
    
    def _load_plugin_file(self, file_path: Path) -> Optional[PluginBase]:
        """
        プラグインファイルを読み込む
        
        Args:
            file_path: プラグインファイルのパス
            
        Returns:
            プラグインインスタンス、失敗時はNone
        """
        try:
            # モジュールを動的にインポート
            spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
            if spec is None or spec.loader is None:
                return None
            
            module = importlib.util.module_from_spec(spec)
            sys.modules[file_path.stem] = module
            spec.loader.exec_module(module)
            
            # PluginBaseを継承したクラスを検索
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                
                if (isinstance(attr, type) and
                    issubclass(attr, PluginBase) and
                    attr is not PluginBase):
                    
                    # プラグインインスタンスを作成
                    plugin_instance = attr()
                    return plugin_instance
            
            logger.warning(f"プラグインクラスが見つかりません: {file_path.name}")
            return None
            
        except Exception as e:
            logger.error(f"プラグインファイルの読み込みエラー ({file_path.name}): {e}")
            return None
    
    def get_plugin(self, plugin_name: str) -> Optional[PluginBase]:
        """
        プラグインを取得
        
        Args:
            plugin_name: プラグイン名
            
        Returns:
            プラグインインスタンス、見つからない場合はNone
        """
        return self.plugins.get(plugin_name)
    
    def get_plugin_list(self) -> List[str]:
        """
        プラグイン名のリストを取得
        
        Returns:
            プラグイン名のリスト
        """
        return list(self.plugins.keys())
    
    def reload_plugins(self, plugin_dir: str) -> int:
        """
        プラグインを再読み込み
        
        Args:
            plugin_dir: プラグインディレクトリのパス
            
        Returns:
            読み込まれたプラグイン数
        """
        # 既存のプラグインをクリーンアップ
        for plugin in self.plugins.values():
            try:
                plugin.cleanup()
            except Exception as e:
                logger.error(f"プラグインのクリーンアップに失敗: {e}")
        
        self.plugins.clear()
        
        # プラグインを再読み込み
        return self.load_plugins(plugin_dir)
    
    def _create_example_plugin(self, plugin_path: Path) -> None:
        """
        サンプルプラグインを作成
        
        Args:
            plugin_path: プラグインディレクトリのパス
        """
        example_code = '''"""
サンプルプラグイン - 単色画面を出力
"""

import numpy as np
from src.plugins.plugin_base import PluginBase


class ColorSourcePlugin(PluginBase):
    """単色画面を出力するサンプルプラグイン"""
    
    def __init__(self):
        self.color = [0, 0, 255]  # 青色 (RGB)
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
'''
        
        try:
            example_file = plugin_path / 'example_color_source.py'
            with open(example_file, 'w', encoding='utf-8') as f:
                f.write(example_code)
            logger.info(f"サンプルプラグインを作成しました: {example_file}")
        except Exception as e:
            logger.error(f"サンプルプラグインの作成に失敗: {e}")
