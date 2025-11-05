# インストールガイド

## 必要要件

### すべてのプラットフォーム共通

- Python 3.8以上
- pip (Pythonパッケージマネージャー)

### OBS Studio

VV-CamはOBS Virtual Cameraを使用します。以下からダウンロードしてインストールしてください。

**OBS Studio 27.0以降が必要です。**

ダウンロード: https://obsproject.com/

### プラットフォーム固有の要件

#### Windows

- Windows 10/11
- Visual C++ Redistributable (通常はOBSインストール時に一緒にインストールされます)

#### macOS

- macOS 10.15 (Catalina) 以降
- Xcode Command Line Tools

```bash
xcode-select --install
```

## インストール手順

### 1. リポジトリのクローン

```bash
git clone https://github.com/yourusername/vv-cam.git
cd vv-cam
```

### 2. 仮想環境の作成 (推奨)

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 4. OBS Virtual Cameraの設定

#### Windows

1. OBS Studioをインストール
2. OBSを一度起動して終了(これにより仮想カメラドライバーがインストールされます)

#### macOS

1. OBS Studioをインストール
2. OBSを起動
3. メニューから「ツール」→「仮想カメラの開始」を一度実行
4. システム環境設定で「セキュリティとプライバシー」→「プライバシー」→「カメラ」でOBSとVV-Camを許可

## 動作確認

```bash
python src/main.py
```

アプリケーションが起動すれば、インストール成功です!

## トラブルシューティング

### Windows: `pyvirtualcam`のインストールエラー

Visual C++ Redistributableがインストールされていない可能性があります。

https://aka.ms/vs/17/release/vc_redist.x64.exe

からダウンロードしてインストールしてください。

### macOS: カメラアクセス権限エラー

システム環境設定で以下を確認:

1. 「セキュリティとプライバシー」を開く
2. 「プライバシー」タブ→「カメラ」
3. Pythonまたはターミナルにチェックを入れる

### `ImportError: No module named 'PySide6'`

依存関係が正しくインストールされていません:

```bash
pip install -r requirements.txt --force-reinstall
```

### 仮想カメラが起動しない

1. OBS Studioがインストールされているか確認
2. OBS Virtual Cameraが有効になっているか確認
3. 他のアプリケーションが仮想カメラを使用していないか確認

Windows の場合、デバイスマネージャーで「OBS Virtual Camera」が表示されているか確認してください。

## アンインストール

### 仮想環境を使用している場合

```bash
# 仮想環境を無効化
deactivate

# プロジェクトディレクトリを削除
cd ..
rm -rf vv-cam  # Linuxの場合
# または Windowsの場合
# rmdir /s vv-cam
```

### グローバルにインストールした場合

```bash
pip uninstall -r requirements.txt
```

## 次のステップ

- [使い方](../README.md#使い方)
- [プラグイン開発](PLUGIN_DEVELOPMENT.md)
