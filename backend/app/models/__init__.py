"""模型包导出，便于统一导入与建表。"""
from app.models.user import User
from app.models.record import DetectRecord
from app.models.category import GarbageCategory
from app.models.knowledge import KnowledgeArticle
from app.models.log import OperationLog

__all__ = ["User", "DetectRecord", "GarbageCategory", "KnowledgeArticle", "OperationLog"]
