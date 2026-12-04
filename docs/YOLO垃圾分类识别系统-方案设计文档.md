# 基于 YOLO 的垃圾分类识别系统 —— 方案设计文档（喂给大模型生成代码用）

> 本文档用途：作为下游大模型（代码生成助手）的唯一需求与设计依据。文档已包含项目背景、本机实测环境、整体架构、技术栈版本、数据集与模型方案、后端 API、数据库表结构、前端页面与 UI 设计、功能模块规则、目录结构、验收标准与生成约束。生成代码时请严格遵循本文档，不得自行更换核心技术栈；如遇本文档未覆盖的细节，按"主流毕设实现 + 最易在 Windows 本机跑通"的原则补全，并在代码注释中注明假设。

---

## 1. 项目概述

### 1.1 背景与目标
- 背景：城市生活垃圾分类推行过程中，居民分类知识不足、误分率高；传统人工分拣效率低、成本高。利用深度学习目标检测技术，通过上传图片或摄像头实时画面自动识别垃圾所属类别并给出处置建议，辅助居民正确分类。
- 项目定位：计算机专业毕业设计 / 课程设计级别的完整 Web 系统，包含 **AI 模型推理 + 前后端分离管理系统 + 数据可视化看板 + 多角色权限**。
- 核心目标：
  1. 基于 YOLO 目标检测模型，对图片/视频流中的垃圾进行检测与四分类（可回收物、厨余垃圾、有害垃圾、其他垃圾），输出边界框、类别与置信度。
  2. 提供 Web 端识别工作台、历史记录、统计看板、分类知识库等完整业务功能。
  3. 区分 **管理员** 与 **普通用户** 两种角色，界面与权限差异化。
  4. 在无独立显卡的 Windows 笔记本上可直接安装、启动并演示（CPU 推理）。

### 1.2 关键词
YOLO（Ultralytics）、目标检测、垃圾分类、PyTorch、ONNX Runtime、Flask、RESTful API、JWT 鉴权、Vue 3、Element Plus、ECharts、MySQL、前后端分离、多角色权限。

### 1.3 分类体系（依据国内生活垃圾分类国标四分类）

| 类别编码 | 中文类别 | 英文标签 | 配色（前端/标注框） | 常见示例 | 处置要点 |
| --- | --- | --- | --- | --- | --- |
| recyclable | 可回收物 | recyclable waste | 蓝色 #3B82F6 | 纸箱、报纸、塑料瓶、易拉罐、玻璃瓶、旧衣物、金属罐 | 清洁干燥后投放，压扁节省空间 |
| kitchen | 厨余垃圾 | kitchen waste | 绿色 #22C55E | 菜叶、果皮、鱼骨、剩饭剩菜、茶渣、蛋壳 | 沥干水分，袋装破袋投放 |
| hazardous | 有害垃圾 | hazardous waste | 红色 #EF4444 | 废电池、过期药品、灯管、油漆桶、杀虫剂容器 | 单独投放，避免破损泄漏 |
| other | 其他垃圾 | other waste | 灰色 #6B7280 | 烟头、纸巾、湿巾、破陶瓷、尿不湿、尘土、一次性餐具 | 除以上三类外的生活垃圾 |

### 1.4 国内外参考依据（资料来源摘要）
- 主流毕设/论文实现路线：YOLOv5/v8/v11 + PyTorch + Flask + Vue3 + Element Plus + MySQL；前端 ECharts 做分类占比与趋势统计。
- 公开数据集：TrashNet（2527 张，glass/paper/cardboard/plastic/metal/trash 6 类）；ModelScope `YizheDev/trash_detection`（约 652MB，中文生活垃圾分类检测集）；华为云垃圾分类大赛数据集；Ultralytics 平台公开的 4 类垃圾检测数据集（约 87.6MB）。
- 模型效率参考：YOLOv8n 约 3.01M 参数、CPU ONNX 推理约 80.4ms/张；YOLO11n 约 2.59M 参数、CPU ONNX 推理约 56.1ms/张，体积更小、CPU 更快，精度与 v8n 基本持平。
- 数据划分常用比例：训练:验证:测试 ≈ 7:1:2（或 8:1:1）；训练时做翻转、亮度/对比度调整、旋转、缩放、模糊、马赛克等增强。

---

## 2. 本机环境实测清单（已在目标电脑上核查）

### 2.1 硬件与系统（实测）

| 项目 | 实测值 | 说明 |
| --- | --- | --- |
| 操作系统 | Windows 11 家庭版 中文版，64 位，内部版本 10.0.26300 | — |
| 机型 | 联想 83K0 | — |
| CPU | 13th Gen Intel Core i5-13420H，8 核 12 线程，主频 2.1GHz | — |
| 内存 | 16 GB（约 15.7 GiB） | — |
| 独立显卡 | **无 NVIDIA 独显**，仅 Intel UHD Graphics 核显 | `nvidia-smi` 不存在 |
| CUDA | **未安装、不可用** | 本机不能做 GPU 训练 / GPU 推理 |
| 磁盘 | C 盘 300GB，空闲约 157GB；D 盘 174.5GB，空闲约 158GB | 项目建议放 D 盘或 C 盘用户目录 |

### 2.2 已装开发环境（实测）

| 软件 | 实测版本 | 备注 |
| --- | --- | --- |
| Python | 3.13.18（当前为沙箱运行时内的解释器） | 已装：numpy 2.5.5、onnxruntime 1.32.0、opencv-python-headless 5.1.0.95；**未装** torch / ultralytics / flask / 数据库驱动 |
| Node.js | v22.23.2 | — |
| npm | 10.9.8 | — |
| Java | OpenJDK 21.0.2 | 本项目后端不使用 Java，仅供环境记录 |
| MySQL | **未安装** | 见 2.3 对策 |

### 2.3 环境约束与对策（生成代码时必须遵守）

1. **无独立显卡、无 CUDA**：
   - 模型训练不在本机完成：在 Colab / 云服务器 / 其他带 GPU 环境完成训练，产出 `best.pt`，再导出为 `best.onnx` 放入本项目；本机只做 **CPU + ONNX Runtime 推理**。
   - 必须选用轻量 n 系列模型（YOLOv8n / YOLO11n），输入分辨率 640×640。
   - 推理代码必须同时兼容：优先加载 `.onnx`（onnxruntime CPU），缺失时回退加载 `.pt`（ultralytics CPU 模式）；模型文件缺失时提供 **mock 推理模式**（返回预设示例结果），保证系统在没有模型文件时也能启动、登录、跑通界面与数据库流程。
2. **Python 版本兼容**：
   - 项目后端新建 **Python 3.11 虚拟环境**（不要直接用系统 3.13，避免 torch/ultralytics 轮子兼容问题）；依赖版本固定在下文第 3 节。
3. **MySQL 未安装**：
   - 数据库层用 SQLAlchemy ORM 隔离，默认配置支持 **SQLite 开箱即用**（零安装即可演示）；同时提供 MySQL 8.0 的连接配置项、建表 SQL 与种子数据脚本，用户装好 MySQL 后改配置即可切换。
4. **Windows 路径与编码**：所有文件读写使用 `pathlib` 或兼容分隔符；上传图片存后端 `uploads/` 目录；接口返回中文不得乱码（UTF-8）。

---

## 3. 技术栈与版本约定

### 3.1 总体架构
前后端分离 + 独立 AI 推理模块，单体部署即可演示：

```
┌──────────────────────────── 浏览器（Vue3  SPA） ────────────────────────────┐
│  登录注册 / 识别工作台 / 摄像头识别 / 历史记录 / 统计看板 / 知识库 / 个人中心 / 管理后台 │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                 │ HTTPS/HTTP  JSON（Axios），JWT Bearer Token
┌───────────────────────────────▼─────────────────────────────────────────────┐
│  后端服务（Flask，Python 3.11）                                                │
│  ├─ 鉴权模块（注册/登录/Profile/改密，JWT）                                     │
│  ├─ 业务模块（识别记录、分类字典、知识库、统计聚合）                              │
│  ├─ 管理模块（用户管理、全局记录管理）                                          │
│  ├─ AI 推理封装（加载 ONNX/PT，预处理→推理→后处理→画框→结果结构化）              │
│  └─ 数据访问层（SQLAlchemy ORM，SQLite 默认 / MySQL 可切）                      │
└───────────────┬───────────────────────────────────────────────┬─────────────┘
                │                                                 │
┌───────────────▼──────────────┐                   ┌──────────▼──────────┐
│  数据库（SQLite / MySQL 8）   │                   │ 模型与静态资源         │
│  用户 / 记录 / 分类 / 知识文章 │                   │ models/best.onnx     │
└──────────────────────────────┘                   │ uploads/ 上传图片     │
                                                    └───────────────────────┘
```

### 3.2 后端技术栈（固定，不得替换）

| 类别 | 选型 | 版本建议 | 用途 |
| --- | --- | --- | --- |
| 语言 | Python | 3.11.x | 后端与推理服务 |
| Web 框架 | Flask | 3.0.x | RESTful API |
| ORM | Flask-SQLAlchemy | 3.1.x | 数据访问，屏蔽 SQLite/MySQL 差异 |
| 数据库驱动 | PyMySQL | 1.1.x | MySQL 连接（切 MySQL 时使用） |
| 鉴权 | Flask-JWT-Extended | 4.6.x | 登录 Token、角色校验装饰器 |
| 密码加密 | Werkzeug（`generate_password_hash` / `check_password_hash`） | 随 Flask | 密码哈希存储，禁止明文 |
| 图像处理 | OpenCV Python | 4.10.x | 读图、画框、缩放、颜色标注 |
| 推理框架 | onnxruntime | 1.18+（本机已装 1.32.0 可复用） | ONNX CPU 推理 |
| 深度学习 | PyTorch（CPU 版） + ultralytics | torch 2.2 CPU；ultralytics 8.3.x | PT 模型回退加载与训练脚本（训练不在本机执行） |
| 数据校验 | 手写校验 + Flask 请求 json/form 解析 | — | 入参非空、类型、文件大小/类型校验 |
| 跨域 | flask-cors | 4.0.x | 前后端本地开发跨域 |
| 配置 | python-dotenv | 1.0.x | `.env` 环境变量 |

### 3.3 前端技术栈（固定，不得替换）

| 类别 | 选型 | 版本建议 | 用途 |
| --- | --- | --- | --- |
| 框架 | Vue 3（Composition API + `<script setup>`） | 3.4.x | SPA |
| 构建工具 | Vite | 5.x | 开发与打包 |
| 语言 | JavaScript（允许 TypeScript，但 JS 优先以降低跑通门槛） | — | — |
| UI 组件库 | Element Plus | 2.x | 表格、表单、弹窗、菜单、卡片、消息提示 |
| 状态管理 | Pinia | 2.x | 登录态、用户信息、字典缓存 |
| 路由 | Vue Router | 4.x | 页面路由与导航守卫（登录/角色拦截） |
| HTTP | Axios | 1.x | 请求封装：Token 注入、401 跳登录、统一错误提示 |
| 图表 | ECharts | 5.x | 饼图、折线图、柱状图、指标卡 |
| 样式 | SCSS + CSS 变量 | — | 主题色、响应式布局 |
| 工具 | dayjs | 1.x | 时间格式化 |

### 3.4 AI 模型方案

#### 3.4.1 模型选型对比与结论

| 模型 | 参数量 | ONNX 体积 | CPU 单图耗时（640） | 生态/教程 | 结论 |
| --- | --- | --- | --- | --- | --- |
| YOLOv8n | 约 3.01M | 约 12.3MB | 约 80.4ms | 资料最多、毕设案例最丰富 | **首选**（默认实现） |
| YOLO11n | 约 2.59M | 约 10.6MB | 约 56.1ms | 较新，结构更高效 | 备选（配置项可切换） |

- 默认按 **YOLOv8n** 实现推理封装；代码中预留 `MODEL_NAME` / 模型路径配置，可平滑替换为 YOLO11n 的 onnx。
- 类别顺序与 `data.yaml` 保持一致，必须与第 1.3 节四分类对应：`0 recyclable, 1 kitchen, 2 hazardous, 3 other`。

#### 3.4.2 训练与数据集（训练脚本随项目提供，但训练在外部 GPU 环境执行）
- 数据集目录结构（YOLO 格式）：

```
datasets/garbage/
├── images/
│   ├── train/   xxx.jpg
│   ├── val/     xxx.jpg
│   └── test/    xxx.jpg
├── labels/
│   ├── train/   xxx.txt
│   ├── val/     xxx.txt
│   └── test/    xxx.txt
└── data.yaml    # path / train / val / test / names 四类别定义
```

- 标注格式：每张图一个同名 `.txt`，每行 `class_id x_center y_center width height`，坐标为归一化到 0~1 的浮点数。
- 划分比例：train:val:test = 7:1:2；类别不均衡时对少类做复制/增强过采样。
- 数据增强：水平/垂直翻转、随机亮度对比度、旋转 ±15°、缩放裁剪、高斯模糊、马赛克（Mosaic）、色彩抖动。
- 训练超参建议：epoch 100~150，batch 16（GPU 环境），输入 640，优化器 SGD/AdamW，初始学习率 0.01，余弦退火；保存最优权重 `best.pt`。
- 评估指标：mAP@0.5、mAP@0.5:0.95、Precision、Recall、F1；输出 PR 曲线、混淆矩阵、损失曲线截图，供毕业论文使用。
- 导出：`yolo export model=best.pt format=onnx imgsz=640`，得到 `best.onnx` 放入后端 `app/models/`。

#### 3.4.3 推理流程（后端封装）
1. 接收图片（multipart 文件或 base64 帧）→ 校验类型（jpg/jpeg/png/webp）与大小（≤ 10MB）。
2. 读取为 OpenCV BGR 图像 → 按模型要求 resize/letterbox 到 640×640，归一化、转 CHW、加 batch 维。
3. 模型推理（onnxruntime CPU；不可用则 ultralytics 加载 pt；模型文件缺失走 mock）。
4. 后处理：置信度阈值 `conf=0.25`，NMS IoU 阈值 `iou=0.45`；过滤低置信框。
5. 结果结构化：每个目标 `{categoryCode, categoryName, confidence, box:{x1,y1,x2,y2}}`；统计各类别数量与最高置信类别。
6. 在原图副本上按类别配色画矩形框 + 标签文字（类别名 + 置信度百分比），保存到 `uploads/`，返回结果图 URL。
7. 记录入库：用户、原图/结果图、识别结果 JSON、主类别、置信度、目标数量、来源（upload/camera）。

---

## 4. 数据库设计

### 4.1 表清单与关系
- `sys_user` 用户表（1）——（N）`detect_record` 识别记录表
- `garbage_category` 分类字典表（1）——（N）`detect_record`、`knowledge_article`
- `knowledge_article` 知识文章表
- `operation_log` 操作日志表（可选，建议提供）

### 4.2 表结构（字段名 / 类型 / 约束 / 说明）

#### 4.2.1 `sys_user` 用户表

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | INT | 主键，自增 | 用户 ID |
| username | VARCHAR(50) | 唯一，非空 | 登录账号 |
| password_hash | VARCHAR(255) | 非空 | Werkzeug 哈希，禁止明文 |
| nickname | VARCHAR(50) | 非空 | 昵称 |
| role | VARCHAR(20) | 非空，默认 `user` | `admin` 管理员 / `user` 普通用户 |
| avatar | VARCHAR(255) | 可空 | 头像 URL |
| phone | VARCHAR(20) | 可空 | 手机号 |
| email | VARCHAR(100) | 可空 | 邮箱 |
| points | INT | 默认 0 | 积分（识别/阅读知识库累计，可选激励） |
| status | TINYINT | 默认 1 | 1 启用 / 0 禁用 |
| created_at | DATETIME | 默认当前时间 | 注册时间 |
| updated_at | DATETIME | 自动更新 | 修改时间 |

初始账号（种子数据，必须内置）：
- 管理员：账号 `admin`，密码 `admin123`，角色 `admin`，昵称"系统管理员"
- 普通用户：账号 `user1`，密码 `123456`；账号 `user2`，密码 `123456`（便于演示差异化权限）

#### 4.2.2 `detect_record` 识别记录表

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | INT | 主键，自增 | 记录 ID |
| user_id | INT | 外键 → sys_user.id | 所属用户 |
| image_url | VARCHAR(255) | 非空 | 原图访问路径 |
| result_url | VARCHAR(255) | 可空 | 画框结果图路径 |
| image_name | VARCHAR(255) | 可空 | 原始文件名 |
| category_id | INT | 外键 → garbage_category.id，可空 | 主类别（置信度最高者） |
| category_code | VARCHAR(20) | 可空 | 主类别编码冗余字段，便于查询 |
| category_name | VARCHAR(50) | 可空 | 主类别名称冗余字段 |
| confidence | FLOAT | 可空 | 主类别置信度 0~1 |
| boxes_count | INT | 默认 0 | 检测到的目标数量 |
| result_json | TEXT | 可空 | 完整识别结果 JSON（数组：类别/置信度/框坐标） |
| source | VARCHAR(10) | 默认 `upload` | `upload` 本地上传 / `camera` 摄像头 |
| created_at | DATETIME | 默认当前时间 | 识别时间 |

#### 4.2.3 `garbage_category` 分类字典表

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | INT | 主键，自增 | 类别 ID |
| code | VARCHAR(20) | 唯一，非空 | `recyclable/kitchen/hazardous/other` |
| name | VARCHAR(50) | 非空 | 中文类别名 |
| color | VARCHAR(20) | 非空 | 类别配色十六进制 |
| icon | VARCHAR(50) | 可空 | 图标标识（前端按 code 映射图标） |
| description | VARCHAR(500) | 可空 | 类别介绍 |
| disposal_tip | VARCHAR(500) | 可空 | 投放/处置建议 |
| examples | VARCHAR(500) | 可空 | 常见示例（逗号分隔） |
| sort_order | INT | 默认 0 | 展示排序 |
| status | TINYINT | 默认 1 | 1 启用 |

#### 4.2.4 `knowledge_article` 知识文章表

| 字段 | 类型 | 约束 | 说明 |
| --- | --- | --- | --- |
| id | INT | 主键，自增 | 文章 ID |
| title | VARCHAR(100) | 非空 | 标题 |
| category_id | INT | 外键，可空 | 关联分类 |
| cover | VARCHAR(255) | 可空 | 封面图 URL |
| summary | VARCHAR(300) | 可空 | 摘要 |
| content | TEXT | 非空 | 正文（支持简单 HTML/分段文本） |
| views | INT | 默认 0 | 阅读量 |
| status | TINYINT | 默认 1 | 1 发布 / 0 草稿 |
| created_at | DATETIME | 默认当前时间 | 发布时间 |
| updated_at | DATETIME | 自动更新 | 更新时间 |

#### 4.2.5 `operation_log` 操作日志表（可选）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | INT 主键自增 | 日志 ID |
| user_id | INT | 操作人 |
| action | VARCHAR(50) | 动作（login/create/delete/update…） |
| detail | VARCHAR(500) | 详情 |
| ip | VARCHAR(50) | 来源 IP |
| created_at | DATETIME | 操作时间 |

### 4.3 种子数据要求
- 四分类字典按 1.3 节全部初始化（含配色、示例、处置建议）。
- 内置 8~12 篇分类知识文章（每类 2~3 篇，内容为常见垃圾判定误区、正确投放方式）。
- **必须内置数百条逼真识别测试记录**（建议 300+ 条，分布到 3 个演示用户、四个类别、近 90 天内随机日期），结果 JSON 含 1~3 个目标、合理置信度区间（0.55~0.98），用于统计看板与历史列表直接展示；种子脚本可重复执行（先清后插或幂等插入）。

---

## 5. 后端 API 设计

### 5.1 通用约定
- 基础路径：`/api`；请求/响应均为 JSON（文件上传除外）。
- 鉴权：除注册、登录、分类字典、知识库公开接口外，其余接口请求头携带 `Authorization: Bearer <access_token>`。
- 统一响应结构：

```json
{ "code": 200, "message": "success", "data": { } }
```

分页响应：

```json
{ "code": 200, "message": "success",
  "data": { "list": [], "total": 0, "page": 1, "pageSize": 10 } }
```

- 错误码：200 成功；400 参数错误；401 未登录/Token 失效；403 无权限；404 不存在；500 服务器异常。全局异常捕获，返回结构化 JSON，不向前端泄漏堆栈。
- 时间格式：`YYYY-MM-DD HH:mm:ss`。

### 5.2 接口清单

#### 5.2.1 认证模块

| 方法 | 路径 | 鉴权 | 入参 | 出参 data | 说明 |
| --- | --- | --- | --- | --- | --- |
| POST | `/api/auth/register` | 否 | `username, password, nickname?, phone?, email?` | `{id, username, nickname, role}` | 注册；用户名唯一校验；密码长度 ≥ 6 |
| POST | `/api/auth/login` | 否 | `username, password` | `{accessToken, user:{id,username,nickname,role,avatar,points}}` | 校验密码，签发 JWT；禁用账号拒绝登录 |
| GET | `/api/auth/profile` | 是 | — | 用户信息对象 | 当前登录人资料 |
| PUT | `/api/auth/profile` | 是 | `nickname?, avatar?, phone?, email?` | 更新后用户信息 | 资料修改 |
| PUT | `/api/auth/password` | 是 | `oldPassword, newPassword` | `{}` | 改密，校验原密码 |

#### 5.2.2 识别模块

| 方法 | 路径 | 鉴权 | 入参 | 出参 data | 说明 |
| --- | --- | --- | --- | --- | --- |
| POST | `/api/detect/image` | 是 | multipart：`file`（图片） | `{recordId, resultUrl, imageUrl, category:{code,name,color,confidence}, items:[{categoryCode,categoryName,confidence,box}], boxesCount}` | 图片上传识别；自动入库 |
| POST | `/api/detect/frame` | 是 | JSON：`{imageBase64, source?}` | 同上（无 recordId 或返回临时结果） | 摄像头逐帧识别（可不落库，或按配置落库） |
| GET | `/api/records` | 是 | 分页 `page,pageSize`；筛选 `categoryCode, startDate, endDate, keyword?` | 分页记录列表（含类别名、配色、置信度、时间、结果图） | 普通用户仅返回本人记录 |
| GET | `/api/records/:id` | 是 | — | 记录详情（含完整 result_json 解析后的 items） | 本人记录可查；管理员可查任意 |
| DELETE | `/api/records/:id` | 是 | — | `{}` | 删除本人记录；管理员可删任意 |

#### 5.2.3 分类字典与知识库

| 方法 | 路径 | 鉴权 | 入参 | 出参 data | 说明 |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/categories` | 否 | — | 四分类数组（code/name/color/icon/description/examples/disposalTip） | 前端字典缓存 |
| GET | `/api/knowledge` | 否 | `categoryCode?, page, pageSize, keyword?` | 分页文章列表（id/title/summary/cover/views/categoryName/createdAt） | 公开浏览 |
| GET | `/api/knowledge/:id` | 否 | — | 文章详情（content 等）；阅读量 +1 | 详情页 |

#### 5.2.4 统计看板模块

| 方法 | 路径 | 鉴权 | 入参 | 出参 data | 说明 |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/stats/overview` | 是 | — | `{totalRecords, todayCount, categoryCount, totalUsers?（管理员）, avgConfidence}` | 顶部指标卡；普通用户统计本人 |
| GET | `/api/stats/category-pie` | 是 | — | `[{code,name,color,count,ratio}]` | 分类占比饼图 |
| GET | `/api/stats/trend` | 是 | `days?`（默认 30） | `[{date, count}]` | 近 N 日识别趋势折线 |
| GET | `/api/stats/top-items` | 是 | — | `[{categoryName,count}]` | 类别排行柱状图 |

#### 5.2.5 管理员模块（角色 `admin`，403 拦截）

| 方法 | 路径 | 鉴权 | 入参 | 出参 data | 说明 |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/admin/users` | 管理员 | `page,pageSize,keyword?,status?` | 分页用户列表（含记录数、积分、状态） | 用户管理 |
| PUT | `/api/admin/users/:id/status` | 管理员 | `status` | 更新后用户 | 启用/禁用 |
| PUT | `/api/admin/users/:id/role` | 管理员 | `role` | 更新后用户 | 角色调整（谨慎，保留至少一个 admin） |
| GET | `/api/admin/records` | 管理员 | 分页 + 同记录筛选 | 全局记录分页 | 查看所有人记录 |
| DELETE | `/api/admin/records/:id` | 管理员 | — | `{}` | 删除任意记录 |

### 5.3 后端分层目录结构

```
backend/
├── app/
│   ├── __init__.py          # Flask 应用工厂：注册蓝图、CORS、ORM、JWT、静态目录
│   ├── config.py            # 配置（环境变量/默认值：数据库 URI、模型路径、上传目录、阈值）
│   ├── extensions.py        # db, jwt, cors 等扩展实例化
│   ├── models/               # SQLAlchemy 模型
│   │   ├── user.py
│   │   ├── record.py
│   │   ├── category.py
│   │   └── knowledge.py
│   ├── schemas/              # 响应序列化/入参校验
│   ├── api/                  # 蓝图（路由层，只做参数接收与响应组装）
│   │   ├── auth.py
│   │   ├── detect.py
│   │   ├── record.py
│   │   ├── category.py
│   │   ├── knowledge.py
│   │   ├── stats.py
│   │   └── admin.py
│   ├── services/            # 业务逻辑层
│   │   ├── detect_service.py # AI 推理调用编排
│   │   ├── record_service.py
│   │   ├── stats_service.py
│   │   └── user_service.py
│   ├── core/                # AI 推理核心封装
│   │   ├── detector.py        # 模型加载（onnx/pt/mock）、推理、后处理、画框
│   │   ├── preprocess.py
│   │   └── postprocess.py
│   ├── utils/                # 哈希、JWT 装饰器、响应封装、文件校验、日期工具
│   ├── models/               # 模型权重文件 best.onnx / best.pt（git 忽略，附说明）
│   └── uploads/              # 上传与结果图存储（运行时生成）
├── scripts/
│   ├── init_db.py            # 建表 + 种子数据（含数百条测试记录）
│   ├── train.py              # 外部 GPU 环境训练脚本（YOLOv8n）
│   └── export_onnx.py        # 权重导出 onnx 脚本
├── .env.example
├── requirements.txt
├── run.py                    # 启动入口（开发模式，端口 5000）
└── README.md
```

---

## 6. 前端设计

### 6.1 页面清单与路由

| 路由 | 页面 | 角色 | 说明 |
| --- | --- | --- | --- |
| `/login` | 登录页 | 公开 | 账号密码登录，跳转工作台 |
| `/register` | 注册页 | 公开 | 新用户注册 |
| `/` | 布局外壳（左侧菜单 + 顶栏 + 内容区） | 登录 | 菜单按角色动态渲染 |
| `/dashboard` | 统计看板 | 登录 | 指标卡 + 饼图 + 折线 + 柱状 |
| `/detect` | 识别工作台 | 登录 | 上传/拖拽识别，原图与结果图对比，结果卡片 |
| `/camera` | 摄像头识别 | 登录 | 调用本地摄像头，逐帧识别，画面叠加结果 |
| `/records` | 历史记录 | 登录 | 筛选、分页、详情弹窗、删除 |
| `/knowledge` | 分类知识库 | 公开/登录 | 分类卡片 + 文章列表 |
| `/knowledge/:id` | 文章详情 | 公开/登录 | 正文展示，阅读量 |
| `/profile` | 个人中心 | 登录 | 资料编辑、修改密码、我的积分 |
| `/admin/users` | 用户管理 | 管理员 | 用户表格、启停、角色调整 |
| `/admin/records` | 全局记录管理 | 管理员 | 所有人记录检索与删除 |
| `/:pathMatch(.*)*` | 404 页 | — | 未匹配路由 |

### 6.2 布局与导航规则
- 登录后进入外壳：左侧深色/浅色侧边导航（Logo + 菜单），顶部栏（面包屑/页面名、用户头像下拉：个人中心、退出登录），右侧内容区卡片化。
- 菜单差异化：
  - 普通用户：统计看板、识别工作台、摄像头识别、历史记录、分类知识库、个人中心。
  - 管理员：在普通用户基础上增加"用户管理""全局记录"。
- 路由守卫：未登录访问受保护页 → 跳 `/login`；非管理员访问 `/admin/*` → 403 提示页。
- 响应式：宽屏侧边栏固定；窄屏（< 768px）侧边栏折叠为抽屉，表格横向滚动，图表自适应宽度。

### 6.3 UI 视觉设计
- **主题色（环保风）**：主色 `#2E9E5B`，渐变 `#34D399 → #10B981`；背景浅灰白 `#F5F7FA`；卡片白色、圆角 12px、柔和阴影 `0 2px 12px rgba(0,0,0,0.08)`。
- **四分类配色**（与字典一致，标签/框/图表扇区统一）：
  - 可回收物 `#3B82F6`（蓝）
  - 厨余垃圾 `#22C55E`（绿）
  - 有害垃圾 `#EF4444`（红）
  - 其他垃圾 `#6B7280`（灰）
- 组件规范：
  - 按钮：主按钮主题绿；危险操作红色；圆角 8px。
  - 表格：斑马纹、悬停高亮、分页器、状态标签 Tag。
  - 表单：行内校验、必填星号、提交 Loading 防重复。
  - 反馈：成功/失败 ElMessage；确认删除 ElMessageBox。
- 识别工作台重点交互：
  - 上传区：虚线框拖拽区，点击选择图片；支持预览缩略图；上传中进度/Loading。
  - 结果区：左右（或上下）对比原图与结果图；结果卡片显示主类别大标签（带类别配色）、置信度进度条、目标数量、处置建议；列出每个目标的类别与置信度；"重新识别""保存记录"（自动已入库）操作。
  - 空状态：未识别时展示引导插画/提示文案。
- 摄像头页：`getUserMedia` 调摄像头，Canvas 定时抽帧（如每 500ms）上传 `/api/detect/frame`，在视频上叠加类别标签与置信度；支持开启/关闭摄像头、截图保存。
- 看板图表：
  - 4 张指标卡：累计识别、今日新增、覆盖类别、平均置信度（管理员加"用户总数"）。
  - 饼图：四分类占比（配色固定）。
  - 折线图：近 30 日识别趋势。
  - 柱状图：各类别识别数量排行。
  - 图表随窗口 resize 自适应；切换时间范围可刷新折线。

### 6.4 前端目录结构

```
frontend/
├── index.html
├── vite.config.js          # 端口 5173；代理 /api → http://127.0.0.1:5000
├── package.json
├── src/
│   ├── main.js
│   ├── App.vue
│   ├── router/index.js     # 路由 + 守卫 + 角色元信息
│   ├── stores/             # Pinia：user（token/info）、dict（分类字典）
│   ├── api/                # Axios 实例 + 各模块接口封装
│   │   ├── request.js
│   │   ├── auth.js
│   │   ├── detect.js
│   │   ├── record.js
│   │   ├── category.js
│   │   ├── knowledge.js
│   │   ├── stats.js
│   │   └── admin.js
│   ├── layout/             # 外壳：Sidebar / Header / AppMain
│   ├── views/
│   │   ├── login/Login.vue
│   │   ├── register/Register.vue
│   │   ├── dashboard/Dashboard.vue
│   │   ├── detect/Detect.vue
│   │   ├── camera/Camera.vue
│   │   ├── records/Records.vue
│   │   ├── knowledge/Knowledge.vue
│   │   ├── knowledge/ArticleDetail.vue
│   │   ├── profile/Profile.vue
│   │   ├── admin/Users.vue
│   │   └── admin/AdminRecords.vue
│   ├── components/         # 可复用：CategoryTag、StatCard、RecordDetailDialog、Uploader…
│   ├── utils/               # 格式化、字典映射、图标映射
│   ├── assets/             # 样式变量、图片、图标
│   └── styles/             # 全局 scss、CSS 变量、主题
└── README.md
```

---

## 7. 功能模块详细规则

### 7.1 用户与权限
- 注册：用户名 4~20 位；密码 ≥ 6 位；昵称默认"用户+随机后缀"；注册即普通用户。
- 登录：成功后 Token 存 Pinia + 本地存储；刷新页面保持登录；Token 失效 401 自动清态跳登录。
- 权限装饰器/路由元：后端 `@admin_required` 校验角色；前端菜单与按钮按角色显隐（仅前端隐藏不作为安全边界，后端必须二次校验）。
- 禁用用户：登录被拒；其历史记录在管理端仍可查看。

### 7.2 识别流程规则
- 图片校验：扩展名 jpg/jpeg/png/webp；大小 ≤ 10MB；损坏图片返回友好错误。
- 结果判定：多个目标时，主类别取所有目标中置信度最高者；`boxes_count` 为目标总数；`result_json` 完整保存所有目标。
- 置信度展示：百分比保留 1 位小数；低于 0.25 的框不显示。
- 图片存储：按日期分目录（`uploads/YYYYMMDD/`），文件名用时间戳 + 随机串，避免覆盖；原图与结果图都落库记录。
- Mock 模式：模型文件缺失时，根据上传图尺寸生成 1~2 个示例目标（类别按字典随机/轮询），结果图用 OpenCV 在纯色底或原图上画框，保证界面流程完整可演示，并在响应中标记 `mock: true`。

### 7.3 历史记录
- 列表字段：结果缩略图、主类别标签、置信度、目标数、来源（上传/摄像头）、识别时间；支持按类别、时间区间筛选；关键字可匹配文件名/类别名。
- 详情：展示结果大图、各目标明细列表、处置建议；本人可删除，删除前二次确认；删除记录同时清理对应图片文件（尽力而为，缺失不报错）。

### 7.4 统计看板
- 普通用户：仅统计本人数据；管理员：统计全平台数据。
- 口径：`todayCount` 按本地日期当天 00:00 起；`avgConfidence` 取记录主类别置信度均值；占比保留 1 位小数。

### 7.5 知识库
- 卡片展示四分类入口（配色 + 图标 + 简介 + 常见示例）；点击进入对应类别文章列表。
- 文章详情阅读量 +1（同一浏览器短时间内重复访问不重复累加，可选）；支持关键字搜索标题/摘要。

### 7.6 个人中心
- 编辑昵称、手机号、邮箱、头像（头像可选上传或占位默认图）；修改密码需校验原密码。
- 展示当前积分与我的识别条数。

### 7.7 管理后台
- 用户管理：分页搜索（用户名/昵称/手机号）、状态筛选；启用/禁用；角色调整；展示该用户记录数与积分。
- 全局记录：跨用户检索，列表显示用户名；可删除任意记录。

---

## 8. 项目根目录与交付物要求

### 8.1 根目录结构

```
garbage-yolo-system/
├── backend/                 # Flask + AI 推理
├── frontend/               # Vue3 + Vite
├── docs/
│   └── YOLO垃圾分类识别系统-方案设计文档.md  # 本文档
├── scripts/
│   ├── setup_env.bat        # 一键创建后端虚拟环境并安装依赖
│   ├── start_backend.bat    # 启动后端
│   ├── start_frontend.bat   # 安装前端依赖并启动
│   └── start_all.bat         # 一键启动前后端（新开两个窗口）
├── README.md                # 总说明：架构、环境、安装、启动、账号、目录、常见问题
└── .gitignore
```

### 8.2 必须交付的内容（验收硬指标）
1. **可直接运行**：在 Windows 上按 README 步骤可完成安装并启动前后端，登录演示全部流程；后端默认 SQLite 零配置跑通。
2. **完整功能闭环**：注册/登录 → 上传识别 → 结果展示 → 记录入库 → 历史查询 → 看板统计 → 知识库浏览 → 个人中心；管理员两套管理页面可用。
3. **大量逼真测试数据**：300+ 条识别记录、3 个演示账号、四分类字典、8~12 篇知识文章，种子脚本一键初始化。
4. **精美 UI**：环保绿主题、四分类配色体系统一、卡片化布局、Element Plus 组件规范、响应式适配；看板图表完整。
5. **AI 推理可插拔**：onnx → pt → mock 三级回退；模型路径、阈值、输入尺寸全部配置化。
6. **配套文档与脚本**：README 含环境要求、依赖安装、数据库初始化、启动命令、默认账号、目录说明、模型替换指南、常见问题；提供 `.bat` 启动/初始化脚本。
7. **代码质量**：分层清晰（路由/服务/模型/工具分离）；关键逻辑中文注释；命名规范；不硬编码 IP/端口（走配置）；接口入参校验；异常统一处理。

### 8.3 后端依赖清单（requirements.txt 锁定方向）

```
Flask==3.0.3
flask-cors==4.0.1
flask-sqlalchemy==3.1.1
flask-jwt-extended==4.6.0
pymysql==1.1.1
python-dotenv==1.0.1
werkzeug==3.0.3
opencv-python==4.10.0.84
numpy==1.26.4
onnxruntime==1.18.1
ultralytics==8.3.0
# torch 为 CPU 版，按 Python 3.11 / Windows 安装命令写入 README，不强制锁死轮子
```

### 8.4 前端依赖方向（package.json）

```
vue ^3.4, vue-router ^4.3, pinia ^2.1, axios ^1.7,
element-plus ^2.8, @element-plus/icons-vue, echarts ^5.5,
dayjs ^1.11, sass ^1.77, vite ^5.3, @vitejs/plugin-vue ^5.1
```

---

## 9. 开发里程碑建议（供排期参考）

| 阶段 | 内容 | 产出 |
| --- | --- | --- |
| M1 骨架 | 工程初始化、配置、数据库模型与种子脚本、JWT 鉴权 | 可建库、注册登录、账号体系跑通 |
| M2 AI 封装 | 推理检测器（onnx/pt/mock 回退）、图片上传识别接口、记录入库 | 上传图片返回结构化结果与结果图 |
| M3 后端业务 | 记录、字典、知识库、统计聚合、管理接口 | 全部 API 可联调 |
| M4 前端 | 布局、路由、登录注册、识别工作台、记录、看板、知识库、个人中心、管理页 | 完整 SPA |
| M5 联调打磨 | 异常处理、响应式、Mock 数据校验、README 与脚本、截图整理 | 可交付成品 |
| M6（外部） | GPU 环境训练/评估/导出 onnx，替换模型文件 | 真实权重 best.onnx 与评估图表 |

---

## 10. 风险与对策

| 风险 | 影响 | 对策 |
| --- | --- | --- |
| 本机无 N 卡、无 CUDA | 无法本地训练、GPU 推理慢 | 训练外移到 Colab/云主机；本机 n 模型 + ONNX Runtime CPU；mock 兜底演示 |
| Python 3.13 与 torch/ultralytics 兼容 | 依赖装不上 | 后端独立 Python 3.11 虚拟环境；README 写明安装命令 |
| MySQL 未安装 | 数据库起不来 | 默认 SQLite；ORM 隔离；提供 MySQL 配置与建表脚本 |
| 模型文件缺失 | 识别功能不可用 | onnx → pt → mock 三级回退；代码不依赖权重也能启动 |
| 类别标注与代码顺序不一致 | 识别结果错位 | 以 `data.yaml` / 字典表为准，集中维护类别映射，前后端共用 code |
| 中文乱码 / Windows 路径问题 | 图片打不开、日志乱码 | 统一 UTF-8；路径用 pathlib；上传目录自动创建 |

---

## 11. 给代码生成大模型的约束（生成前必读）

1. **不得更换核心技术栈**：后端 Flask + SQLAlchemy + JWT；前端 Vue3 + Element Plus + ECharts；模型 YOLO 轻量 n 系列；数据库 SQLite 默认、MySQL 可切。
2. **先搭骨架再填业务**：按第 5.3 / 6.4 节目录结构生成；模型、接口、页面命名与本文档一致。
3. **安全基线**：密码哈希存储；接口鉴权与后端角色校验；SQL 走 ORM 防注入；上传文件做类型/大小校验；不向前端返回堆栈信息。
4. **演示优先**：保证无模型、无 MySQL 环境下系统仍可登录、浏览、看种子数据与看板；mock 数据要逼真。
5. **文档随行**：每个后端模块、前端关键组件写中文注释；README 写清从零启动的每一步；`.bat` 脚本可双击运行。
6. **数据真实感**：测试记录的日期、置信度、类别分布要自然，不要全是同一天或同一置信度；图片缺失时前端用占位图。
7. **可扩展**：模型类别、阈值、分页大小、上传限制均走配置；预留后续接入摄像头视频流、TensorRT/OpenVINO 加速的接口位置。
