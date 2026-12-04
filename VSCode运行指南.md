# VSCode 运行指南

> 项目路径：`D:\demo4\garbage-yolo-system`
> 后端 Flask（端口 5000） + 前端 Vue3/Vite（端口 5173），数据库默认 SQLite，开箱即用。

## 一、打开项目

1. 启动 VSCode；
2. 菜单 **文件 → 打开文件夹**，选择 `D:\demo4\garbage-yolo-system`；
3. 按 `` Ctrl+` `` 打开终端（终端面板）。

## 二、启动后端（终端 1）

在第一个终端粘贴执行：

```powershell
cd D:\demo4\garbage-yolo-system\backend
.\venv\Scripts\python.exe run.py
```

看到下面字样表示后端启动成功：

```
Running on http://127.0.0.1:5000
```

## 三、启动前端（终端 2）

点击终端面板右上角 `+` 新建第二个终端，粘贴执行：

```powershell
cd D:\demo4\garbage-yolo-system\frontend
npm.cmd run dev
```

看到下面字样表示前端启动成功：

```
Local: http://127.0.0.1:5173/
```

## 四、访问系统

浏览器打开：

```
http://127.0.0.1:5173
```

### 默认登录账号

| 角色 | 账号 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `admin123` |
| 普通用户 | `user1` | `123456` |
| 普通用户 | `user2` | `123456` |

## 五、常用补充指令

### 重置数据库（清空后重新写入种子数据：3 用户 / 10 文章 / 320 条记录）

```powershell
cd D:\demo4\garbage-yolo-system\backend
.\venv\Scripts\python.exe scripts\init_db.py
```

### 前端依赖丢失时重新安装

```powershell
cd D:\demo4\garbage-yolo-system\frontend
npm install
```

### 选择 Python 解释器（可选，用于 F5 调试后端）

1. `Ctrl+Shift+P` 打开命令面板；
2. 输入并选择 **Python: Select Interpreter**；
3. 选择 `backend\venv\Scripts\python.exe`；
4. 打开后端 `.py` 文件后按 `F5` 即可调试启动。

## 六、启动顺序与注意事项

1. **先起后端，再起前端**：前端通过 Vite 代理把 `/api`、`/uploads` 转发到 `127.0.0.1:5000`，后端不在线时接口会报错。
2. 端口占用时：后端默认 5000、前端默认 5173，被占用请先关闭占用进程或修改对应配置。
3. 无模型权重时系统自动进入 **Mock 演示模式**，识别结果为示例数据，界面与业务流程可完整跑通；接入真实模型见根目录 `README.md` 第八节。
4. 若 PowerShell 提示“无法加载文件，因为在此系统上禁止运行脚本”，直接使用本文的 `.\venv\Scripts\python.exe` 全路径方式运行即可，无需修改执行策略。

## 七、后台任务（可选）

已在 `.vscode\tasks.json` 预定义任务，`Ctrl+Shift+P` → **Tasks: Run Task** 可选择：

- 启动后端 Flask (:5000)
- 启动前端 Vite (:5173)
- 初始化数据库（种子数据）
