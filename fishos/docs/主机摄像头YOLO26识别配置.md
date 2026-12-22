# 主机摄像头 YOLO26 识别配置

Fish OS Desktop 使用 Ultralytics YOLO26 进行主机本地物体识别：GPU 模式使用 YOLO26s，CPU 模式使用 YOLO26n。摄像头共享服务提供画面，ONNX Runtime 在运行客户端的 Ubuntu 主机执行推理，识别结果与对应原始帧一起显示。本配置自 0.8.0 后接入，当前 0.9.0 继续沿用该模型配置。

## 默认配置

| 项目          | 配置                                                                            |
| ------------- | ------------------------------------------------------------------------------- |
| GPU 模型      | YOLO26s                                                                         |
| CPU 模型      | YOLO26n                                                                         |
| 自动模式      | 优先 YOLO26s CUDA；CUDA 不可用或初始化失败时改用 YOLO26n CPU                    |
| 显式 GPU 模式 | GPU 不可用时报错，不静默切换 CPU                                                |
| 输入          | 640×640，居中等比例补边，RGB，像素归一化至 0～1                                 |
| 模型输出      | end2end 检测输出 `[1,300,6]`，每项为四个框坐标、置信度及类别编号                |
| 类别          | COCO 80 类，中文标签；识别设置可筛选常用类别                                    |
| 置信度        | 后端保留至少 15% 的候选，界面默认展示至少 40%，可调至 15%～90%                  |
| 实时策略      | 每次取最新帧，不排队补算历史；处理频率上限约 8 FPS                              |
| 过期处理      | 超过 0.5 秒的待处理帧跳过；超过 1.5 秒的处理结果丢弃；画面超过 2 秒未更新则清除 |

识别只用于观察，不估算物体距离、不参与路径规划或自动刹车。识别故障不终止导航。当前没有跨帧目标跟踪，也不保存检测历史；已有视频录制仍保存原始画面。

## 安装与启用

本次配置在源码版客户端中生效，生产构建已更新；现有已安装客户端不会自动切换模型，尚未重新打包安装。开发试用从 `desktop_app` 目录运行 `npm run dev`，已运行的源码客户端需重新启动后加载新主进程与模型配置。

1. 打开「运行诊断 → 运行环境」，查看可选的本地视觉识别区域。
2. 首次使用先断开设备并关闭导航环境，再安装 GPU 或 CPU 视觉环境。GPU 安装包含独立环境的 CUDA/cuDNN 运行库；系统需要已有可用 NVIDIA 驱动，安装器不修改系统驱动。
3. 点击「检查识别环境」。检查会核对两份 ONNX 模型的 SHA-256，并确认 Python 依赖；CUDA 是否真正可用以模型启动结果为准。
4. 连接设备并发现摄像头，在设备遥控或任务中心的摄像头区域点击「开启物体识别」。初次试用可在识别设置中明确选择 GPU。
5. 查看工具栏提示中的实际模型、GPU/CPU、FPS 与处理延迟；按现场情况调整置信度和类别。

「导航时自动识别」由用户偏好控制，默认未开启；巡检计划可单独勾选执行时识别。任务关联的识别会话在任务结束后释放；如果还有手动预览会话，识别会继续运行。

开发环境也可以在仓库根目录安装或检查依赖：

```bash
python3 tools/vision-runtime.py --profile "$HOME/.config/fishos-desktop" --install gpu
python3 tools/vision-runtime.py --profile "$HOME/.config/fishos-desktop"
```

纯 CPU 主机将 `--install gpu` 改为 `--install cpu`。两种 ONNX Runtime wheel 不应同时存在，安装器会先卸载另一种。Python 环境位于 `~/.config/fishos-desktop/vision-runtime`。已具备正常工作的旧版识别环境时，无需因更换模型而重装依赖。

## 新 Ubuntu 主机部署

当前部署路径面向 Ubuntu x86_64 桌面主机。按现有固定依赖，建议使用 Ubuntu 22.04 / 24.04 的系统 Python 3.10 / 3.12；ONNX Runtime GPU 1.22.0 与 NumPy 1.26.4 的 Linux x86_64 wheel 交集为 Python 3.10～3.12。ARM / Jetson 不属于当前 x64 客户端发布目标，需要单独适配。

### 1. 准备客户端与系统依赖

准备包含本次 YOLO26 改动的完整源码，或由该源码重新构建的 Desktop 安装包。当前已发布的旧 0.8.0 安装包不包含本次模型切换；仅复制新模型不能替代配套 worker 和解析代码。

源码部署应同时携带 `tools/` 与 `vendor/vision/`，包括 `yolo26s.onnx`、`yolo26n.onnx`、`manifest.json` 和许可证。重新构建的客户端会自动携带这些资源。新机无需重新导出模型，也无需安装 PyTorch 或 Ultralytics。

在新机器安装基础依赖：

```bash
sudo apt update
sudo apt install python3 python3-venv
python3 --version
uname -m
```

后续识别环境安装命令用运行 Desktop 的普通用户执行，不使用 `sudo`。不要从旧机器复制 `vision-runtime` 虚拟环境；在新机重建，避免 Python 路径及平台依赖不匹配。

### 2. GPU 主机准备驱动

有 NVIDIA 显卡且计划使用 GPU 时先运行 `nvidia-smi`。若驱动已正常工作，直接进入下一步；无 NVIDIA GPU 时跳过本节，选择 CPU 安装。

未安装驱动时，可使用 Ubuntu 的「附加驱动」界面，或按官方推荐使用驱动工具：

```bash
sudo apt install ubuntu-drivers-common
ubuntu-drivers list
sudo ubuntu-drivers install
```

安装结束后重启，再执行 `nvidia-smi` 确认显卡可用。以上是新机管理员准备步骤，Fish OS 安装器不会执行驱动安装或重启。运行库与驱动仍需兼容，GPU 是否可用以第 4 步实际推理为准。

GPU 安装器使用 `onnxruntime-gpu[cuda,cudnn]==1.22.0` 将 CUDA/cuDNN 运行库装入独立环境；当前方案无需额外安装完整 CUDA Toolkit。

### 3. 安装识别环境

界面方式：启动包含新改动的客户端，在「运行诊断 → 运行环境」安装 GPU 或 CPU 视觉环境，再点击「检查识别环境」。首次安装需能访问 Python 包仓库；GPU 下载包含运行库，耗时与网络有关。

源码方式：进入新机器的 Fish OS 仓库根目录，执行：

```bash
# NVIDIA GPU 主机
python3 tools/vision-runtime.py --profile "$HOME/.config/fishos-desktop" --install gpu

# 安装后检查
python3 tools/vision-runtime.py --profile "$HOME/.config/fishos-desktop"
```

没有 NVIDIA GPU 时，将安装命令最后的 `gpu` 改成 `cpu`，其余不变。此步骤部署的是主机识别环境；源码客户端自身的 Node/Electron 依赖与启动步骤见 [Desktop README](../desktop_app/README.md)。

### 4. 验收实际推理

在仓库根目录，GPU 主机执行：

```bash
~/.config/fishos-desktop/vision-runtime/bin/python tools/test-vision.py --device gpu
```

成功输出应包含 `"device": "GPU"`、`"model": "YOLO26s"` 和至少 8 帧结果。CPU 主机使用 `--device cpu`，成功输出应为 `CPU` 与 `YOLO26n`。默认输入是灰色测试图，检测列表为空是正常现象；如需验证物体类别，附加 `--image /绝对路径/样例.jpg --expected-label 狗`，替换为样例中实际类别。

测试使用本机模拟视频流，无需连接实车。安装环境的 `ready: true` 和 CUDA provider 列表只证明依赖可导入；实际 GPU 模型推理通过才完成 GPU 验收。正式安装包用户也可在摄像头识别工具栏核对实际模型与设备。

完成后在客户端摄像头区域开启识别：GPU 显示 YOLO26s，CPU 显示 YOLO26n；自动模式可能因 GPU 初始化失败而回退 CPU，应核对实际设备提示。

部署依据：[Ubuntu NVIDIA 驱动安装](https://ubuntu.com/server/docs/how-to/graphics/install-nvidia-drivers/)、[ONNX Runtime CUDA 运行库安装](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html#preload-dlls)、[NumPy 1.26.4 发布文件](https://pypi.org/project/numpy/1.26.4/#files)、[ONNX Runtime GPU 1.22.0 发布文件](https://pypi.org/project/onnxruntime-gpu/1.22.0/#files)。

## 模型资源与维护

`vendor/vision/manifest.json` 记录两个模型的官方来源、原始权重与 ONNX 的 SHA-256、Ultralytics 版本和导出参数。客户端使用随源码或安装包携带的 ONNX 文件，开启识别时不从网络下载模型，也不需要 PyTorch 或 Ultralytics Python 包。

模型维护使用独立导出环境，避免将训练依赖安装到客户端视觉环境：

```bash
python3 -m venv /tmp/fishos-yolo26-export
/tmp/fishos-yolo26-export/bin/python -m pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu
/tmp/fishos-yolo26-export/bin/python -m pip install ultralytics==8.4.174 onnx==1.17.0 numpy==1.26.4 sympy==1.13.1
/tmp/fishos-yolo26-export/bin/python tools/export-vision-models.py --weights-dir /tmp/fishos-yolo26-weights
```

导出工具只下载固定版本的官方权重并校验源文件 SHA-256，再生成 ONNX 与清单。当前使用静态 batch 1、FP32、opset 17、end2end 输出，不启用额外 NMS 或 ONNX 简化。不要直接用其他输出格式的 ONNX 覆盖模型；预处理、输出解析及清单必须配套。

Ultralytics 代码与模型采用 AGPL-3.0 或企业授权。模型许可证保存在 `vendor/vision/YOLO26-LICENSE`；闭源商业分发前需按官方授权条件处理。旧 YOLOX 模型及其 Apache-2.0 许可证保留供追溯，不再是当前默认模型。

## 离线验证与故障排查

使用客户端视觉环境的 Python 运行模型转换与回退检查：

```bash
~/.config/fishos-desktop/vision-runtime/bin/python tools/test-vision-model.py
~/.config/fishos-desktop/vision-runtime/bin/python tools/test-vision.py --device cpu
~/.config/fishos-desktop/vision-runtime/bin/python tools/test-vision.py --device gpu
~/.config/fishos-desktop/vision-runtime/bin/python tools/test-vision.py --device auto
```

`test-vision.py` 提供本机 Unix socket 的模拟视频流，不连接实车。可增加 `--image /绝对路径/样例.jpg --expected-label 狗` 验证已知目标；类别应与样例实际内容一致。

| 现象               | 排查方式                                                                                         |
| ------------------ | ------------------------------------------------------------------------------------------------ |
| GPU 不可用         | 先运行 `nvidia-smi`，检查 GPU 视觉环境是否安装；显式 GPU 会报错，可用自动模式或 CPU 模式继续试用 |
| 模型校验或尺寸失败 | 使用同一版本的两个 ONNX 文件和 manifest，重新导出或恢复配套资源；不要删除校验绕过错误            |
| 识别框错位         | 确认使用 YOLO26 的居中补边、RGB 归一化和 end2end 输出，不能沿用 YOLOX 的解码方式                 |
| 无框或误检多       | 检查类别筛选、置信度、光照及目标是否属于模型支持类别；降低阈值会同时增加误检候选                 |
| FPS 低或延迟高     | 查看实际运行设备；自动模式可能回退到 CPU。用固定样例区分主机推理耗时与摄像头网络延迟             |

验证日志与本次主机测量见 [YOLO26 试用验证记录](reviews/yolo26-trial-2026-10-09/validation.md)。正式使用前仍需用现场视频复核漏检、误检、运动模糊和弱光效果。

参考：[Ultralytics YOLO26](https://docs.ultralytics.com/models/yolo26/)、[ONNX 导出](https://docs.ultralytics.com/modes/export/)、[授权说明](https://www.ultralytics.com/license)。
