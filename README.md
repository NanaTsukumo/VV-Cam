# VV-Cam - Virtual Video Camera

## 概要
VV-CamはWindows/Mac対応のオープンソース仮想カメラソフトウェアです。
画面キャプチャ、ウィンドウキャプチャを仮想カメラとして出力できます。

## 主な機能
- 🖥️ **画面全体キャプチャ**: 複数ディスプレイ対応
- 🪟 **ウィンドウキャプチャ**: 特定のウィンドウを選択してキャプチャ
- 🎥 **仮想カメラ出力**: Zoom、Teams、Google Meetなどで使用可能
- 🔌 **プラグインシステム**: ユーザーが独自の入力ソースを追加可能
- 🎨 **リアルタイムプレビュー**: キャプチャ内容をリアルタイム表示

## 必要要件

### 共通
- Python 3.8以上
- OBS Studio (OBS Virtual Cameraを使用)

### Windows
- Windows 10/11
- OBS Studio 27.0以降

### macOS
- macOS 10.15 (Catalina) 以降
- OBS Studio 27.0以降

## インストール

```bash
# リポジトリのクローン
git clone https://github.com/yourusername/vv-cam.git
cd vv-cam

# 依存関係のインストール
pip install -r requirements.txt
```

## 使い方

```bash
# アプリケーションの起動
python src/main.py
```

1. 入力ソースを選択 (画面全体 or ウィンドウ)
2. 「仮想カメラ開始」ボタンをクリック
3. ZoomやTeamsなどでカメラデバイスとして選択

## プラグイン開発

`plugins/`ディレクトリにプラグインを配置することで、独自の入力ソースを追加できます。

### プラグイン例

```python
from src.plugins.plugin_base import PluginBase
import numpy as np

class MyPlugin(PluginBase):
    def get_name(self):
        return "My Custom Source"
    
    def initialize(self):
        # 初期化処理
        pass
    
    def capture_frame(self):
        # フレームを返す (numpy array, RGB format)
        return np.zeros((720, 1280, 3), dtype=np.uint8)
    
    def cleanup(self):
        # クリーンアップ処理
        pass
```

詳細は `docs/PLUGIN_DEVELOPMENT.md` を参照してください。

## アーキテクチャ

```
src/
├── core/              # コアエンジン
│   ├── engine.py      # メインエンジン
│   └── config.py      # 設定管理
├── capture/           # キャプチャモジュール
│   ├── screen.py      # 画面キャプチャ
│   └── window.py      # ウィンドウキャプチャ
├── virtual_cam/       # 仮想カメラ
│   └── camera.py      # カメラインターフェース
├── plugins/           # プラグインシステム
│   ├── plugin_base.py # プラグインベースクラス
│   └── loader.py      # プラグインローダー
└── gui/              # GUI
    └── main_window.py # メインウィンドウ
```

## ライセンス
MIT License

## 貢献
プルリクエストを歓迎します!

## サポート
問題が発生した場合は、GitHubのIssuesでご報告ください。
