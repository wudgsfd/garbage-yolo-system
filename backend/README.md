# 后端服务（Flask + AI 推理）

## 启动

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts\init_db.py
python run.py
```

默认监听 `http://127.0.0.1:5000`，健康检查：`GET /api/health`。

## 配置

复制 `.env.example` 为 `.env`，可调整端口、数据库连接、模型路径、置信度 / NMS 阈值、上传限制等。

## 目录说明

- `app/api/`：路由蓝图，只做参数接收与响应组装。
- `app/services/`：业务逻辑编排。
- `app/models/`：SQLAlchemy 模型。
- `app/core/`：推理封装（`detector.py` 三级回退；`preprocess.py` / `postprocess.py`；`categories.py` 类别映射）。
- `app/weights/`：放置 `best.onnx` / `best.pt`。
- `app/uploads/`：上传原图与结果图。
- `scripts/init_db.py`：建表 + 种子数据；`train.py` / `export_onnx.py`：外部 GPU 环境训练与导出。

## 推理回退顺序

`best.onnx`（ONNX Runtime CPU）→ `best.pt`（Ultralytics CPU）→ Mock 演示模式。无权重时系统仍可完整启动与演示。
