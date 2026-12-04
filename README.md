# 基于 YOLO 的垃圾分类识别系统

> 计算机毕设 / 课设级完整 Web 系统：**AI 目标检测 + 前后端分离管理后台 + 数据可视化看板 + 多角色权限**。
> 后端 Flask + SQLAlchemy + JWT，前端 Vue 3 + Element Plus + ECharts，数据库默认 SQLite 零安装开箱即用。

---

## 一、功能概览

- **图片识别**：上传垃圾图片，YOLO 检测四分类（可回收物 / 厨余垃圾 / 有害垃圾 / 其他垃圾），输出边界框、类别、置信度与处置建议。
- **摄像头识别**：调用本地摄像头逐帧识别，画面叠加类别标签与置信度，支持截图保存。
- **历史记录**：按类别、时间区间、关键字筛选，查看详情、删除记录。
- **统计看板**：6 张指标卡（累计 / 今日 / 类别 / 目标数 / 平均置信度 / 角色专属）；分类占比、来源占比环形图，识别趋势折线、分类堆叠趋势、类别排行、置信度分布共 6 类图表，附最近记录与用户排行。
- **分类知识库**：四分类科普卡片 + 文章列表与详情，阅读量统计。
- **多角色权限**：管理员 / 普通用户两套界面、菜单分组与看板内容；管理端支持用户管理（启停、角色调整）、全局记录检索删除、知识文章内容管理（发布 / 编辑 / 上下架 / 删除）。
- **AI 推理三级回退**：ONNX → PT → Mock。未放置模型权重时自动进入 Mock 演示模式，系统全流程可跑通。

## 二、技术栈

| 端 | 技术 |
| --- | --- |
| 后端 | Python 3.11+、Flask 3.0、Flask-SQLAlchemy、Flask-JWT-Extended、Werkzeug、flask-cors、python-dotenv、PyMySQL |
| AI 推理 | ONNX Runtime（CPU）/ Ultralytics YOLO（回退）/ Mock 兜底；OpenCV 图像处理 |
| 前端 | Vue 3（Composition API）、Vite 5、Pinia、Vue Router 4、Axios、Element Plus 2、ECharts 5、SCSS、dayjs |
| 数据库 | SQLite（默认，零安装）；可切换 MySQL 8.0（ORM 隔离） |

## 三、目录结构

```
garbage-yolo-system/
├── backend/                 # Flask 后端 + AI 推理
│   ├── app/
│   │   ├── api/             # 路由蓝图（auth/detect/record/category/knowledge/stats/admin）
│   │   ├── services/        # 业务逻辑层
│   │   ├── models/          # SQLAlchemy 数据模型
│   │   ├── core/            # AI 推理封装（detector / preprocess / postprocess / categories）
│   │   ├── utils/           # 响应封装、权限装饰器等
│   │   ├── weights/         # 模型权重 best.onnx / best.pt（自行放入）
│   │   └── uploads/         # 上传与结果图（运行时生成）
│   ├── scripts/             # init_db / train / export_onnx
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
├── frontend/                # Vue 3 + Vite 前端
│   ├── src/
│   │   ├── api/  stores/  router/  layout/  views/  components/  utils/  styles/
│   └── package.json
├── docs/                    # 方案设计文档
├── scripts/                 # Windows 一键脚本
│   ├── setup_env.bat        # 初始化后端环境 + 建库种子
│   ├── start_backend.bat
│   ├── start_frontend.bat
│   └── start_all.bat
└── README.md
```

## 四、环境要求

- 操作系统：Windows 10 / 11（64 位）
- Python：**3.11.x** 推荐（本机若仅有 3.13，核心业务依赖可安装；torch / ultralytics 建议在 3.11 环境安装）
- Node.js：18+（推荐 20 / 22），npm 随附
- 无需独立显卡、无需安装 MySQL、无需预置模型权重即可演示

## 五、快速启动（Windows）

### 方式一：一键脚本（推荐）

1. 双击 `scripts\setup_env.bat`：创建后端虚拟环境、安装依赖、初始化数据库与种子数据。
2. 双击 `scripts\start_all.bat`：同时启动后端（:5000）与前端（:5173），浏览器自动打开前端。

### 方式二：命令行分步启动

**后端：**

```bat
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts\init_db.py
python run.py
```

**前端（另开终端）：**

```bat
cd frontend
npm install
npm run dev
```

访问前端地址：http://127.0.0.1:5173 ，后端接口：http://127.0.0.1:5000 。

## 六、默认演示账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `admin123` |
| 普通用户 | `user1` | `123456` |
| 普通用户 | `user2` | `123456` |

## 七、数据库与种子数据

- 首次启动后端自动建表；运行 `python scripts\init_db.py` 写入种子数据（可重复执行，先清后插）。
- 种子包含：四分类字典、3 个演示账号、10 篇知识文章、**320 条**近 90 天内的逼真识别记录（四分类分布、置信度 0.55~0.98、1~3 个目标），供看板与历史列表直接展示。

### 切换到 MySQL 8.0

1. 在 MySQL 中创建库 `garbage_yolo`（utf8mb4）。
2. 复制 `backend\.env.example` 为 `backend\.env`，注释 `DATABASE_URI`，启用并修改：

```
SQLALCHEMY_DATABASE_URI=mysql+pymysql://root:你的密码@127.0.0.1:3306/garbage_yolo?charset=utf8mb4
```

3. 重新运行 `python scripts\init_db.py` 即可。

## 八、接入真实 YOLO 模型与多模型切换

系统预置 5 个可在界面上全局切换的检测模型，注册表见 `backend\app\core\model_registry.py`：

| Key | 模型 | 架构 |
| --- | --- | --- |
| `yolo26n` | YOLO26n | Ultralytics YOLO26（2026 最新 SOTA） |
| `yolo11n` | YOLO11n | Ultralytics YOLO11 |
| `yolov8n` | YOLOv8n | Ultralytics YOLOv8 |
| `yolov5n` | YOLOv5n | Ultralytics YOLOv5 |
| `rtdetr-r18` | RT-DETR-R18 | Transformer DETR 对比项 |

接入真实权重：

1. 在带 GPU 的环境（Colab / 云服务器）训练，产出 `*.pt`，再导出 ONNX（输入 640）。
2. 按模型 key 命名放入 `backend\app\weights\`，例如 `yolo26n.onnx` / `yolo26n.pt`；旧版 `best.onnx` / `best.pt` 仍兼容，自动挂到默认模型 `yolo26n`。
3. 类别顺序必须为：`0 recyclable, 1 kitchen, 2 hazardous, 3 other`，与 `app\core\categories.py` 一致。
4. 在看板 / 识别工作台 / 摄像头页的「切换模型」下拉中选择目标模型，全局即时生效。

每个模型加载优先级：ONNX → PT → Mock；阈值、输入尺寸在注册表对应模型条目内配置。未放置权重的模型自动进入 Mock 演示模式。

## 九、常见问题

- **前端接口 401 / 跳转登录**：Token 失效属正常行为，重新登录即可；后端未启动时请先确认 :5000 服务在线。
- **识别结果为示例数据并提示 Mock**：说明 `weights/` 下没有模型权重，系统处于演示模式，接入 ONNX/PT 后即为真实推理结果。
- **图片中文乱码 / 路径报错**：统一使用 UTF-8，路径由 `pathlib` 处理；上传目录自动创建。
- **pip 安装 torch / ultralytics 失败**：多为 Python 版本兼容问题，建议新建 Python 3.11 虚拟环境再安装；核心业务可在无 AI 依赖下以 Mock 模式运行。

## 十、主要接口（节选）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register` | 注册 |
| POST | `/api/auth/login` | 登录，返回 JWT |
| POST | `/api/detect/image` | 上传图片识别（multipart） |
| POST | `/api/detect/frame` | 摄像头帧识别（base64） |
| GET | `/api/detect/engine` | 当前激活模型与推理模式、阈值、输入尺寸 |
| GET | `/api/detect/models` | 全部预置模型列表与当前激活模型 |
| POST | `/api/detect/models/switch` | 全局切换检测模型（body: `{key}`） |
| GET | `/api/records` | 历史记录分页（本人） |
| GET | `/api/categories` | 四分类字典（公开） |
| GET | `/api/knowledge` | 知识文章分页（公开） |
| GET | `/api/stats/overview` | 看板指标汇总 |
| GET | `/api/stats/category-pie` `/source-pie` `/trend` `/trend-by-category` `/confidence-buckets` `/top-items` `/recent` `/user-rank` | 看板图表数据 |
| GET | `/api/admin/users` | 管理员：用户分页 |
| PUT | `/api/admin/users/:id/status` `/role` | 管理员：启停 / 角色调整 |
| GET/POST | `/api/admin/articles` | 管理员：文章列表 / 发布 |
| PUT/DELETE | `/api/admin/articles/:id` | 管理员：编辑 / 上下架 / 删除文章 |

统一响应结构：`{ "code": 200, "message": "success", "data": ... }`。
