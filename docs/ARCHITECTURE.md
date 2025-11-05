# VV-Cam 設計ドキュメント

## システム概要

VV-Camは、画面やウィンドウをキャプチャして仮想カメラデバイスとして出力するクロスプラットフォームアプリケーションです。

## アーキテクチャ

### レイヤー構造

```
┌─────────────────────────────────────┐
│         GUI Layer (PySide6)         │
│      - MainWindow                   │
│      - Settings Dialog              │
└─────────────────────────────────────┘
                 ↓
┌─────────────────────────────────────┐
│      Core Engine Layer              │
│      - CaptureEngine                │
│      - Config Management            │
└─────────────────────────────────────┘
                 ↓
┌──────────────────┬──────────────────┐
│  Capture Layer   │  Virtual Camera  │
│  - Screen        │  - pyvirtualcam  │
│  - Window        │                  │
│  - Plugins       │                  │
└──────────────────┴──────────────────┘
```

### コンポーネント

#### 1. Core Engine (`src/core/`)

**CaptureEngine**
- キャプチャソースと仮想カメラを統合管理
- マルチスレッドでフレームキャプチャループを実行
- プラグインシステムの管理

**Config**
- アプリケーション設定の読み込み/保存
- JSON形式で設定を永続化

#### 2. Capture Layer (`src/capture/`)

**ScreenCapture**
- `mss`ライブラリを使用した画面キャプチャ
- 複数ディスプレイ対応

**WindowCapture**
- プラットフォーム固有のウィンドウキャプチャ
- Windows: Win32 API
- macOS: Quartz API

#### 3. Virtual Camera (`src/virtual_cam/`)

**VirtualCamera**
- `pyvirtualcam`を使用した仮想カメラ出力
- OBS Virtual Cameraバックエンド

#### 4. Plugin System (`src/plugins/`)

**PluginBase**
- プラグインの抽象基底クラス
- 統一されたインターフェース

**PluginLoader**
- プラグインの動的読み込み
- プラグインライフサイクル管理

#### 5. GUI Layer (`src/gui/`)

**MainWindow**
- PySide6ベースのメインインターフェース
- リアルタイムプレビュー
- ソース選択とカメラコントロール

## データフロー

```
┌──────────────┐
│ Capture      │
│ Source       │
│ (Screen/     │
│  Window/     │
│  Plugin)     │
└──────┬───────┘
       │ capture_frame()
       ↓
┌──────────────┐
│ Frame        │
│ (numpy array)│
│ RGB, HxWx3   │
└──────┬───────┘
       │
       ├─────────────────┐
       │                 │
       ↓                 ↓
┌──────────────┐  ┌──────────────┐
│ Virtual      │  │ Preview      │
│ Camera       │  │ (GUI)        │
│ (OBS)        │  │              │
└──────────────┘  └──────────────┘
       │
       ↓
┌──────────────┐
│ Video Apps   │
│ (Zoom, Teams)│
└──────────────┘
```

## スレッドモデル

### メインスレッド
- GUIイベント処理
- ユーザー入力ハンドリング
- プレビュー更新

### キャプチャスレッド
- フレームキャプチャループ
- FPS制御
- 仮想カメラへのフレーム送信

### 同期
- Qt SignalとSlotによるスレッド間通信
- フレームデータの受け渡しは`frame_received`シグナル経由

## プラグインシステム

### プラグインライフサイクル

```
1. Discovery
   └→ PluginLoader.load_plugins()
       └→ plugins/*.pyをスキャン

2. Loading
   └→ importlib による動的インポート
       └→ PluginBaseを継承したクラスを検索

3. Initialization
   └→ plugin.initialize()
       └→ リソースの確保

4. Execution
   └→ plugin.capture_frame() (繰り返し呼び出し)
       └→ フレームデータを返す

5. Cleanup
   └→ plugin.cleanup()
       └→ リソースの解放
```

### プラグインインターフェース

```python
class PluginBase(ABC):
    @abstractmethod
    def get_name(self) -> str: ...
    
    @abstractmethod
    def get_description(self) -> str: ...
    
    @abstractmethod
    def initialize(self) -> bool: ...
    
    @abstractmethod
    def capture_frame(self) -> Optional[np.ndarray]: ...
    
    @abstractmethod
    def cleanup(self) -> None: ...
```

## エラーハンドリング

### エラーの伝播

1. **低レベル** (Capture/Plugin)
   - ログに記録
   - `None`または`False`を返す

2. **中レベル** (Engine)
   - エラーをキャッチ
   - 適切なフォールバック
   - ログに記録

3. **高レベル** (GUI)
   - ユーザーにメッセージボックスで通知
   - 操作の中止または再試行

## パフォーマンス最適化

### フレームレート制御

```python
frame_duration = 1.0 / fps
while running:
    start_time = time.time()
    
    # フレームキャプチャと送信
    capture_and_send_frame()
    
    # FPS調整のためのスリープ
    elapsed = time.time() - start_time
    sleep_time = frame_duration - elapsed
    if sleep_time > 0:
        time.sleep(sleep_time)
```

### メモリ管理

- フレームバッファの再利用
- 不要なコピーの最小化
- リソースの適切な解放

## セキュリティ考慮事項

1. **プラグインの実行**
   - ユーザーが配置したプラグインは信頼されたコードとして実行
   - サンドボックス化は現在未実装

2. **画面キャプチャの権限**
   - macOS: カメラアクセス権限が必要
   - Windows: 特別な権限不要

## 今後の拡張性

### 予定されている機能

1. **フィルターシステム**
   - フレームに対するリアルタイムエフェクト
   - プラグイン可能な設計

2. **設定UI改善**
   - 解像度/FPSのGUIからの変更
   - ホットキーサポート

3. **録画機能**
   - 出力映像の保存

4. **オーディオサポート**
   - システムオーディオのキャプチャ
   - 仮想オーディオデバイスへの出力

## 依存関係

### コアライブラリ

- **PySide6**: GUIフレームワーク
- **pyvirtualcam**: 仮想カメラインターフェース
- **mss**: 高速画面キャプチャ
- **numpy**: 画像処理
- **opencv-python**: 画像変換・リサイズ

### プラットフォーム固有

- **Windows**: pywin32 (ウィンドウキャプチャ)
- **macOS**: pyobjc (ウィンドウキャプチャ)

## テスト戦略

### ユニットテスト
- 各モジュールの独立したテスト
- モックを使用した外部依存の排除

### 統合テスト
- エンドツーエンドのフロー確認
- 実際のデバイスを使用したテスト

### 手動テスト
- 様々なビデオ会議アプリでの動作確認
- パフォーマンステスト

## ビルドとデプロイ

### 開発環境

```bash
python src/main.py
```

### スタンドアロン配布 (将来)

PyInstallerを使用したバイナリ化:

```bash
pyinstaller --onefile --windowed src/main.py
```

## ライセンスとクレジット

- ライセンス: MIT
- OBS Studio: GPL v2
- 各種Pythonライブラリは各々のライセンスに従う
