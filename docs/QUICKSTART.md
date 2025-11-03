# クイックスタートガイド

このガイドでは、VV-Camを5分で起動するための手順を説明します。

## 前提条件

- Python 3.8以上がインストールされている
- OBS Studioがインストールされている ([ダウンロード](https://obsproject.com/))

## インストール

### 1. リポジトリをクローンまたはダウンロード

```bash
git clone https://github.com/yourusername/vv-cam.git
cd vv-cam
```

### 2. 依存関係をインストール

```bash
pip install -r requirements.txt
```

## 実行

```bash
python src/main.py
```

## 使い方

### 基本的な使用方法

1. **ソースを選択**
   - 「ソース選択」から「画面」「ウィンドウ」「プラグイン」のいずれかを選択
   - ディスプレイ番号、ウィンドウ名、またはプラグイン名を選択
   - 「適用」ボタンをクリック

2. **仮想カメラを起動**
   - 「カメラ起動」ボタンをクリック
   - プレビューエリアにキャプチャされた映像が表示されます

3. **ビデオ会議アプリで使用**
   - Zoom、Teams、Google Meetなどで「OBS Virtual Camera」を選択
   - VV-Camでキャプチャしている映像が表示されます

### 画面キャプチャ

接続されているディスプレイ全体をキャプチャします。

1. ソース選択で「画面」を選択
2. ディスプレイ番号を選択(例: ディスプレイ 1)
3. 「適用」→「カメラ起動」

### ウィンドウキャプチャ

特定のウィンドウのみをキャプチャします。

1. ソース選択で「ウィンドウ」を選択
2. キャプチャしたいウィンドウ名を選択
3. 「適用」→「カメラ起動」

**注意**: ウィンドウを最小化すると正しくキャプチャできません。

### プラグインを使用

カスタムソースやエフェクトを使用できます。

1. ソース選択で「プラグイン」を選択
2. 使用したいプラグインを選択
3. 「適用」→「カメラ起動」

## 設定

設定ファイルは `~/.vv-cam/config.json` に保存されます。

デフォルト設定:
- 解像度: 1280x720
- フレームレート: 30 FPS

## トラブルシューティング

### 仮想カメラが起動しない

1. OBS Studioがインストールされているか確認
2. OBSを一度起動して仮想カメラ機能を有効化
3. 他のアプリケーションが仮想カメラを使用していないか確認

### プレビューが表示されない

1. 正しいソースが選択されているか確認
2. ウィンドウキャプチャの場合、ウィンドウが最小化されていないか確認

### Zoom/Teamsで映像が表示されない

1. VV-Camで「カメラ起動」ボタンを押したか確認
2. ビデオ会議アプリで「OBS Virtual Camera」が選択されているか確認
3. macOSの場合、カメラのアクセス権限が許可されているか確認

## 次のステップ

- [完全なインストールガイド](INSTALLATION.md)
- [プラグイン開発ガイド](PLUGIN_DEVELOPMENT.md)
- [アーキテクチャドキュメント](ARCHITECTURE.md)

## カスタムプラグインの作成

簡単なプラグインを作成してみましょう:

1. `plugins/my_plugin.py`を作成

```python
import numpy as np
from src.plugins.plugin_base import PluginBase

class MyPlugin(PluginBase):
    def get_name(self):
        return "My Plugin"
    
    def get_description(self):
        return "My custom video source"
    
    def initialize(self):
        return True
    
    def capture_frame(self):
        # 緑色の画面を生成
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        frame[:, :] = [0, 255, 0]  # Green
        return frame
    
    def cleanup(self):
        pass
```

2. VV-Camを再起動
3. 「プラグイン」リストから「My Plugin」を選択

詳細は[プラグイン開発ガイド](PLUGIN_DEVELOPMENT.md)を参照してください。

## フィードバック

問題や要望があれば、GitHubのIssueでお知らせください!
