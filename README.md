# pothole_yolov12
基于深度学习YOLOv12的道路坑洼识别检测系统

# 基于深度学习 YOLOv12 的道路坑洼识别检测系统

> 完整复刻版 —— PyQt5 科幻风界面 + YOLOv12 单类别（pothole）道路坑洼检测
> 支持 **图片 / 视频 / 摄像头** 三种检测模式、双画面对比、结果表格、参数实时调节。

---

## 一、项目介绍

本系统基于 YOLOv12 目标检测算法，针对单一类别 `pothole`（道路坑洼）进行训练与优化，
并配套图形化界面与用户管理（登录 / 注册）模块。

| 项目 | 说明 |
|------|------|
| 检测算法 | YOLOv12（n / s / m / b / l / x 六种规模） |
| 检测类别 | 1 类：`pothole` |
| 训练集 | 1265 张（约 70.9%） |
| 验证集 | 401 张（约 22.5%） |
| 测试集 | 118 张（约 6.6%） |
| 界面框架 | PyQt5（深色科幻风） |
| 检测模式 | 图片 / 视频 / 实时摄像头 |

### 核心特性

- ✅ **用户登录注册**：密码 SHA-256 加盐哈希，本地 `accounts.json` 存储，密码长度 ≥ 6 位
- ✅ **三种检测模式**：图片（JPG/JPEG/PNG/BMP）、视频（MP4/AVI/MOV）、实时摄像头（默认设备 0）
- ✅ **双画面对比**：同屏显示原始画面与检测结果画面
- ✅ **数据可视化**：实时表格展示检测目标的类别、置信度及坐标 (x, y)
- ✅ **智能参数调节**：置信度 / IoU 阈值滑块与数值框双向联动，动态优化检测精度
- ✅ **科幻风交互界面**：深色主题、发光边框、悬停辉光、自定义滑块 / 表格 / 下拉框
- ✅ **多线程高性能架构**：独立 `QThread` 检测线程，保障界面流畅、响应迅速无卡顿
- ✅ **结果保存**：图片结果保存为 JPG，视频检测自动保存为 MP4，统一输出到 `results/`
- ✅ **无边框窗口**：可拖动、可缩放、自定义标题栏

---

## 二、项目结构

```
pothole_yolov12/
├── main.py               # 主程序：检测线程 + 主窗口业务逻辑
├── UiMain.py             # 主界面 UI 定义（界面构建 + 样式表）
├── LoginWindow.py        # 登录 / 注册界面 + 账户管理
├── train.py              # 模型训练脚本
├── prepare_dataset.py    # 数据集整理与划分工具
├── test_system.py        # 自动化测试脚本（68 项断言，离屏运行）
├── render_ui.py          # UI 截图渲染工具
├── app_paths.py          # 路径解析（兼容源码 / exe 两种环境）
├── build.spec            # PyInstaller 打包配置
├── build.bat             # Windows 一键打包
├── data.yaml             # 数据集配置文件
├── requirements.txt      # 依赖清单
├── run.bat               # Windows 一键启动
├── setup.bat             # Windows 一键安装依赖
├── accounts.json         # 账户信息（首次运行自动生成）
├── results/              # 检测结果输出目录
├── weights/              # 本地模型权重目录（可选）
├── docs/screenshots/     # 界面截图
├── datasets/
│   └── pothole/          # 数据集（images/ + labels/）
│       ├── images/{train,val,test}/
│       └── labels/{train,val,test}/
└── README.md
```

---

## 三、界面展示

### 登录 / 注册界面

![登录界面](docs/screenshots/01_login.png)

### 主界面

![主界面](docs/screenshots/02_main.png)

**界面布局说明：**

| 区域 | 内容 |
|------|------|
| 顶部标题栏 | 系统名称、用户、FPS 指示、窗口控制按钮 |
| 顶部工具条 | 模型选择、置信度滑块 + 数值框、IoU 滑块 + 数值框 |
| 中部双画面 | 左侧「原始画面」、右侧「检测结果」，实时同步渲染 |
| 操作按钮行 | 图片 / 视频 / 摄像头 / 停止 / 保存 |
| 底部表格 | 序号、类别、置信度、坐标 (x, y) |
| 状态栏 | 当前状态 + 最后更新时间戳 |

---

## 四、快速开始

```bash
# 1) 一键安装依赖（Windows）
setup.bat

# 2) 启动系统
run.bat

# 或者手动执行
python main.py
```

首次启动会自动下载 `yolo12n.pt` 权重到 `weights/` 目录。若已有训练好的 `best.pt`，
将其放入 `weights/` 并改名即可被自动加载。

### 运行自动化测试

```bash
python test_system.py
```

覆盖登录注册、界面构建、参数联动、图片/视频检测全流程、线程停止管理、
表格渲染与状态栏共 **66 项断言**，离屏运行无需交互。

---

## 五、项目环境配置

### 1. 创建虚拟环境

**方式一：Anaconda（推荐）**

```bash
conda create -n yolov12 python==3.9
conda activate yolov12
```

**方式二：venv**

```bash
python -m venv venv
venv\Scripts\activate        # Windows
```

### 2. 安装 PyTorch

```bash
# CPU 版
pip install torch torchvision torchaudio

# GPU 版（CUDA 12.1，按实际环境选择）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. 安装其余依赖

```bash
pip install -r requirements.txt
```

### 4. PyCharm 配置

- `File → Settings → Project → Python Interpreter`
- 选择 `yolov12` 虚拟环境的 `python.exe`
- 运行配置：`main.py`，工作目录设为项目根目录

---

## 六、数据集准备

### 方式 A：使用准备脚本自动整理

将原始图片与 `.txt` 标注放在同一目录，然后：

```bash
python prepare_dataset.py --src "F:\道路坑洼检测数据集" --out datasets/pothole
```

脚本会按 **1265 / 401 / 118** 的比例自动划分，并生成 `data.yaml`。

### 方式 B：手动组织目录

```
datasets/pothole/
├── images/
│   ├── train/    # 1265 张
│   ├── val/      #  401 张
│   └── test/     #  118 张
└── labels/
    ├── train/    # 与图片同名的 .txt
    ├── val/
    └── test/
```

`data.yaml` 内容：

```yaml
train: datasets/pothole/images/train
val: datasets/pothole/images/val
test: datasets/pothole/images/test

nc: 1
names: ['pothole']
```

---

## 七、模型训练

```bash
# 默认：yolo12s, 100 epochs, batch 8
python train.py

# 指定模型与超参
python train.py --model yolo12n --epochs 200 --batch 16 --device 0
```

对应 ultralytics 原始命令：

```bash
yolo detect train data=data.yaml model=yolo12s.pt epochs=100 batch=8 device=0 workers=0
```

### 模型规模选择

| 模型 | 参数量 | 适用场景 |
|------|--------|----------|
| `yolo12n` | ~2.6M | 嵌入式设备、边缘计算，速度最快 |
| `yolo12s` | ~9.5M | 实时任务，速度与精度平衡 |
| `yolo12m` | ~20M | 中等算力，兼顾速度与精度 |
| `yolo12b` | ~29M | 常规应用场景 |
| `yolo12l` | ~49M | 精度要求较高 |
| `yolo12x` | ~72M | 精度最高，推理开销最大 |

### 训练结果产物

```
runs/exp/
├── weights/
│   ├── best.pt     # 最佳权重（推荐用于部署）
│   └── last.pt     # 最后一轮权重
├── results.csv     # 训练曲线数据
├── results.png     # 训练曲线图
├── confusion_matrix.png
└── val_batch0_pred.jpg
```

部署时把 `best.pt` 复制到项目根目录或 `weights/` 目录即可被程序自动识别。

---

## 八、运行系统

```bash
python main.py
```

**操作流程：**

1. 启动后弹出登录窗口 → 首次使用请先「注册」（密码 ≥ 6 位）
2. 登录成功进入主界面
3. 左侧选择模型、调节置信度 / IoU 阈值
4. 选择检测模式：
   - **图片检测** → 选择 JPG/JPEG/PNG/BMP 文件
   - **视频检测** → 选择 MP4/AVI/MOV 文件（自动保存结果视频）
   - **摄像头检测** → 实时流检测（默认摄像头 0）
5. 右侧上方显示「原始画面 / 检测结果」双画面，下方表格列出每个目标的类别、置信度与坐标
6. **保存结果** 将当前检测图保存至 `results/`

### 快捷操作

| 操作 | 说明 |
|------|------|
| 拖动标题栏 | 移动无边框窗口 |
| `☐` 按钮 | 最大化 / 还原 |
| `✕` 按钮 | 关闭（自动释放摄像头与视频写入器） |
| 滑块 ↔ 数值框 | 双向联动，调节后立即生效 |

---

## 九、核心代码说明

### 登录注册验证（`LoginWindow.py`）

```python
def handle_login(self):
    username = self.username_input.text().strip()
    password = self.password_input.text().strip()
    if not username or not password:
        QMessageBox.warning(self, "警告", "用户名和密码不能为空！")
        return
    if username in self.accounts and \
            self.accounts[username] == _hash_password(password):
        self.accept()          # 验证通过
    else:
        QMessageBox.warning(self, "错误", "用户名或密码错误！")

def handle_register(self):
    if len(password) < 6:       # 密码长度 ≥ 6 位
        QMessageBox.warning(self, "警告", "密码长度至少为6位！")
```

### 多重检测模式（`main.py`）

```python
# 图片检测
file_path, _ = QFileDialog.getOpenFileName(
    self, "选择图片", "", "图片文件 (*.jpg *.jpeg *.png *.bmp)")
self._start_thread(file_path, conf, iou)

# 视频检测
file_path, _ = QFileDialog.getOpenFileName(
    self, "选择视频", "", "视频文件 (*.mp4 *.avi *.mov)")
self._start_thread(file_path, conf, iou)

# 实时摄像头（设备号 0）
self._start_thread(0, conf, iou)
```

### 线程管理（`main.py`）

```python
class DetectionThread(QThread):
    frame_received = pyqtSignal(np.ndarray, np.ndarray, list)

    def run(self):
        while self.running:                       # 多线程检测循环
            results = self.model(frame, conf=self.conf, iou=self.iou)
            self.frame_received.emit(original_frame, result_frame, detections)
```

### 沉浸式可视化（`UiMain.py`）

```python
def display_image(self, label, image):
    q_img = QImage(image.data, w, h, bytes_per_line, QImage.Format_RGB888)
    pixmap = QPixmap.fromImage(q_img)
    label.setPixmap(pixmap.scaled(label.size(), Qt.KeepAspectRatio))
```

### 参数配置联动（`UiMain.py` / `main.py`）

```python
def update_confidence(self, value):
    confidence = value / 100.0
    self.confidence_spinbox.setValue(confidence)   # 滑块 → 数值框
    self.confidence_label.setText(f"置信度阈值: {confidence:.2f}")

def update_iou(self, value):
    iou = value / 100.0
    self.iou_spinbox.setValue(iou)
```

### UI 美学设计（`UiMain.py`）

```python
def create_button(text, color):
    return f"""
QPushButton {{
    border: 1px solid {color};
    color: {color};
    border-radius: 6px;
}}
QPushButton:hover {{
    background-color: {self.lighten_color(color, 10)};
    box-shadow: 0 0 10px {color};      # 悬停发光效果
}}
"""
```

### 动态状态栏（`main.py`）

```python
def update_status(self, message):
    self.status_bar.showMessage(
        f"状态: {message} | 最后更新: {time.strftime('%Y-%m-%d %H:%M:%S')}")
```

---

## 十、系统流程

```
用户登录 / 注册
      ↓
选择检测模式（图片 / 视频 / 摄像头）
      ↓
调整检测参数（置信度、IoU）
      ↓
开始检测 → 多线程推理 → 双画面 + 表格实时刷新
      ↓
可选：保存检测结果（图片 JPG / 视频 MP4）
      ↓
停止检测或切换其他模式
```

---

## 十一、打包为 exe

本项目已提供完整的 PyInstaller 配置，并在本机**实际构建并验证通过**。

### 一键打包

```bat
build.bat
```

产物位于：

```
dist\PotholeDetection\
├── PotholeDetection.exe   ← 双击运行
├── _internal\             ← 依赖与内置权重（不要删除）
└── data\                  ← 运行时自动生成：accounts.json + results\
```

> **分发时必须复制整个 `PotholeDetection` 文件夹**，不能只拷 exe。

### 手动打包

```bat
venv\Scripts\python.exe -m PyInstaller build.spec --noconfirm --clean
```

### 为什么用 onedir 而不是单文件 exe

| 方案 | 体积 | 启动速度 | 适用 |
|------|------|----------|------|
| **onedir（当前）** | ~0.95 GB（文件夹） | 快（约 3 秒） | ✅ 推荐：torch/ultralytics 依赖很大 |
| onefile 单 exe | ~1 GB（单个） | 慢（每次解压 ~1GB 到临时目录） | ❌ 不推荐 |

### 打包后的路径规则

`app_paths.py` 会自动区分环境：

| 数据 | 源码运行 | exe 运行 |
|------|----------|----------|
| 内置权重 | `weights/` | `_internal/weights/`（只读） |
| 用户权重 | `weights/` | `exe同级/data/weights/`（优先） |
| 账户文件 | `accounts.json` | `exe同级/data/accounts.json` |
| 检测结果 | `results/` | `exe同级/data/results/` |

所以升级模型时，把训练好的 `best.pt` 改名为 `yolo12n.pt` 放进
`data\weights\` 即可覆盖内置权重，**重新打包都不需要**。

### 打包踩坑记录

- `torch` 运行时需要 `torchgen`，**不能**在 spec 的 `excludes` 中排除它
- 不要对 torch 的 DLL 使用 UPX 压缩（会损坏），spec 中已设 `upx=False`
- `console=False` 隐藏控制台；排错时改成 `True` 重新打包即可看到报错

---

## 十二、常见问题

**Q1：提示「模型加载失败」？**
程序会优先加载项目 `weights/` 目录下的 `yolo12n.pt` 等权重；若不存在则由 ultralytics
自动从官方地址下载。请检查网络，或手动下载权重放入 `weights/` 目录。

**Q2：摄像头打不开？**
- Windows 下确认应用有摄像头权限
- 设备号不是 0 时，修改 `main.py` 中 `self._start_thread(0, conf, iou)` 的参数

**Q3：检测不到目标？**
- 降低置信度阈值（滑块向左）
- 确认使用的是训练过的 `best.pt` 而非 COCO 预训练的 `yolo12s.pt`（后者不认识 pothole）

**Q4：视频检测保存的视频无法播放？**
`mp4v` 编码在部分播放器上兼容性不佳，可改用 `avc1` 编码或安装完整版 OpenCV。

**Q5：训练时提示找不到数据？**
检查 `data.yaml` 中的路径是否为相对项目根目录的路径，或传入绝对路径。

---

## 十三、参考

- Ultralytics YOLO — https://docs.ultralytics.com/
- YOLOv12 — https://github.com/sunsmelljie/YOLOv12
- PyQt5 文档 — https://doc.qt.io/qtforpython-5/

