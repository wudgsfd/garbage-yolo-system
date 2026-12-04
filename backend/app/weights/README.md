# 模型权重目录

把训练得到的权重文件放到本目录。系统预置 5 个可在界面上切换的检测模型，
模型清单与权重文件名见 `app/core/model_registry.py`。

## 权重命名规则

| 模型 key | ONNX 权重 | PT 权重 |
| --- | --- | --- |
| `yolo26n` | `yolo26n.onnx` | `yolo26n.pt` |
| `yolo11n` | `yolo11n.onnx` | `yolo11n.pt` |
| `yolov8n` | `yolov8n.onnx` | `yolov8n.pt` |
| `yolov5n` | `yolov5n.onnx` | `yolov5n.pt` |
| `rtdetr-r18` | `rtdetr-r18.onnx` | `rtdetr-r18.pt` |

兼容旧版：`best.onnx` / `best.pt` 仍会被识别，并自动挂到默认模型 `yolo26n`。

## 三级回退策略

每个模型独立按以下顺序自动选择，无需手工切换代码：

1. 存在对应 ONNX → 使用 ONNX Runtime（CPU）推理；
2. 否则存在对应 PT → 使用 ultralytics（CPU）加载；
3. 两者都缺失 → 进入 **Mock 演示模式**，返回示例目标结果，保证界面与业务流程可完整跑通。

## 无权重时能否演示？

可以。未放置任何权重文件时，5 个模型均以 Mock 模式启动，登录、上传识别、摄像头识别、历史记录、统计看板、知识库等功能均可演示；识别结果为内置示例数据，结果图在上传图上按示例框绘制。

## 替换 / 新增模型

- 替换：把某模型导出的 ONNX 按上表命名放入本目录即可，无需改动代码。
- 新增：在 `model_registry.py` 的 `MODELS` 中追加一条配置（key、名称、权重文件名、输入尺寸、阈值、展示元数据）。

类别顺序必须为：`0 recyclable, 1 kitchen, 2 hazardous, 3 other`。
