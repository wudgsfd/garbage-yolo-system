"""应用配置：从环境变量 / .env 读取，提供默认值。

设计原则：
- 数据库默认 SQLite 开箱即用；切 MySQL 只需在 .env 配置 SQLALCHEMY_DATABASE_URI。
- 模型路径、阈值、上传限制全部配置化，便于替换真实权重。
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# backend 目录（app 的上一级）
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _get_db_uri() -> str:
    """优先使用显式 MySQL 配置，否则回退 SQLite。"""
    explicit = os.getenv("SQLALCHEMY_DATABASE_URI")
    if explicit:
        return explicit
    sqlite_path = BASE_DIR / os.getenv("DATABASE_URI", "sqlite:///garbage.db").replace("sqlite:///", "")
    return f"sqlite:///{sqlite_path.as_posix()}"


class Config:
    # ---- 服务 ----
    PORT = int(os.getenv("FLASK_PORT", "5000"))
    ENV = os.getenv("FLASK_ENV", "development")

    # ---- 数据库 ----
    SQLALCHEMY_DATABASE_URI = _get_db_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # ---- JWT ----
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "garbage-yolo-secret-2026")
    JWT_ACCESS_TOKEN_EXPIRES = 60 * 60 * 24 * 7  # 7 天

    # ---- AI 模型 ----
    MODEL_ONNX_PATH = str(BASE_DIR / os.getenv("MODEL_ONNX_PATH", "app/weights/best.onnx"))
    MODEL_PT_PATH = str(BASE_DIR / os.getenv("MODEL_PT_PATH", "app/weights/best.pt"))
    MODEL_IMGSZ = int(os.getenv("MODEL_IMGSZ", "640"))
    CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.25"))
    IOU_THRESHOLD = float(os.getenv("IOU_THRESHOLD", "0.45"))

    # ---- 上传 ----
    UPLOAD_DIR = BASE_DIR / "app" / "uploads"
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
    ALLOWED_EXTENSIONS = {x.strip() for x in os.getenv("ALLOWED_EXTENSIONS", "jpg,jpeg,png,webp").split(",")}

    # 四分类固定顺序（必须与训练 data.yaml 一致）
    CATEGORY_ORDER = ["recyclable", "kitchen", "hazardous", "other"]

    @staticmethod
    def ensure_dirs():
        """确保上传目录存在。"""
        Config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
