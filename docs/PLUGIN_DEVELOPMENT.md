# プラグイン開発ガイド

VV-Camのプラグインシステムを使用して、独自の入力ソースを追加できます。

## プラグインの基本

プラグインは`PluginBase`クラスを継承したPythonクラスです。

### 必須メソッド

```python
from src.plugins.plugin_base import PluginBase
import numpy as np

class MyPlugin(PluginBase):
    def get_name(self) -> str:
        """プラグイン名を返す"""
        return "My Custom Source"
    
    def get_description(self) -> str:
        """プラグインの説明を返す"""
        return "カスタム入力ソースの説明"
    
    def initialize(self) -> bool:
        """
        プラグインを初期化
        Returns:
            成功時True
        """
        # 初期化処理をここに記述
        return True
    
    def capture_frame(self):
        """
        フレームをキャプチャして返す
        Returns:
            RGB形式のnumpy array (H, W, 3)
        """
        # フレームを生成/キャプチャ
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        return frame
    
    def cleanup(self) -> None:
        """クリーンアップ処理"""
        # リソースの解放などをここに記述
        pass
```

### オプションメソッド

```python
def get_version(self) -> str:
    """プラグインのバージョン"""
    return "1.0.0"

def get_author(self) -> str:
    """プラグインの作者"""
    return "Your Name"

def has_settings(self) -> bool:
    """設定画面を持つか"""
    return True

def show_settings(self) -> None:
    """設定画面を表示"""
    # 設定画面の実装
    pass
```

## プラグインの配置

作成したプラグインは`plugins/`ディレクトリに`.py`ファイルとして配置します。

```
VV-Cam/
└── plugins/
    ├── my_plugin.py
    ├── another_plugin.py
    └── ...
```

## プラグイン例

### 例1: グラデーション生成プラグイン

```python
"""
グラデーション生成プラグイン
"""

import numpy as np
from src.plugins.plugin_base import PluginBase

class GradientPlugin(PluginBase):
    def __init__(self):
        self.width = 1280
        self.height = 720
        self.offset = 0
    
    def get_name(self) -> str:
        return "Gradient Generator"
    
    def get_description(self) -> str:
        return "アニメーションするグラデーションを生成"
    
    def initialize(self) -> bool:
        self.offset = 0
        return True
    
    def capture_frame(self):
        # グラデーションフレームを生成
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        for y in range(self.height):
            color_value = int((y / self.height * 255 + self.offset) % 255)
            frame[y, :] = [color_value, 0, 255 - color_value]
        
        self.offset = (self.offset + 2) % 255
        return frame
    
    def cleanup(self) -> None:
        pass
```

### 例2: Webカメラ入力プラグイン

```python
"""
Webカメラ入力プラグイン
"""

import cv2
import numpy as np
from src.plugins.plugin_base import PluginBase

class WebcamPlugin(PluginBase):
    def __init__(self):
        self.camera = None
        self.camera_index = 0
    
    def get_name(self) -> str:
        return "Webcam Input"
    
    def get_description(self) -> str:
        return "Webカメラからの映像を入力"
    
    def initialize(self) -> bool:
        self.camera = cv2.VideoCapture(self.camera_index)
        if not self.camera.isOpened():
            return False
        
        # 解像度を設定
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        return True
    
    def capture_frame(self):
        if self.camera is None or not self.camera.isOpened():
            return None
        
        ret, frame = self.camera.read()
        if not ret:
            return None
        
        # BGR -> RGB変換
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return frame
    
    def cleanup(self) -> None:
        if self.camera is not None:
            self.camera.release()
```

### 例3: 画像ファイル読み込みプラグイン

```python
"""
画像ファイル読み込みプラグイン
"""

import cv2
import numpy as np
from src.plugins.plugin_base import PluginBase

class ImageFilePlugin(PluginBase):
    def __init__(self):
        self.image_path = "image.jpg"  # 読み込む画像のパス
        self.frame = None
    
    def get_name(self) -> str:
        return "Image File Source"
    
    def get_description(self) -> str:
        return "静止画像ファイルを入力として使用"
    
    def initialize(self) -> bool:
        # 画像を読み込み
        img = cv2.imread(self.image_path)
        if img is None:
            return False
        
        # BGR -> RGB変換とリサイズ
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.frame = cv2.resize(img, (1280, 720))
        return True
    
    def capture_frame(self):
        return self.frame
    
    def cleanup(self) -> None:
        self.frame = None
```

## デバッグのヒント

### ロギング

```python
import logging

logger = logging.getLogger(__name__)

class MyPlugin(PluginBase):
    def initialize(self) -> bool:
        logger.info("プラグインを初期化しました")
        return True
    
    def capture_frame(self):
        try:
            # フレーム生成
            frame = self._generate_frame()
            return frame
        except Exception as e:
            logger.error(f"フレーム生成エラー: {e}")
            return None
```

### エラーハンドリング

- `initialize()`で初期化に失敗した場合は`False`を返す
- `capture_frame()`でエラーが発生した場合は`None`を返す
- リソース(ファイル、カメラなど)は必ず`cleanup()`で解放する

## 注意事項

1. **フレーム形式**: 必ずRGB形式の`numpy.ndarray`を返してください
2. **フレームサイズ**: デフォルトは1280x720ですが、設定で変更可能です
3. **パフォーマンス**: `capture_frame()`は高頻度で呼ばれるため、効率的な実装を心がけてください
4. **スレッドセーフ**: `capture_frame()`は別スレッドから呼ばれる可能性があります

## プラグインの配布

プラグインを配布する場合:

1. プラグインファイル(`.py`)
2. README(使い方、依存関係)
3. ライセンス情報

を含めることを推奨します。

## サンプルプラグイン

`plugins/example_color_source.py`にサンプルプラグインがあります。参考にしてください。
