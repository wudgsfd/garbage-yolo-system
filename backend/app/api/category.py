"""分类字典蓝图（公开）。"""
from flask import Blueprint

from app.models.category import GarbageCategory
from app.utils.response import success

bp = Blueprint("category", __name__, url_prefix="/api/categories")


@bp.get("")
def list_categories():
    categories = GarbageCategory.query.filter_by(status=1).order_by(
        GarbageCategory.sort_order.asc()).all()
    return success([c.to_dict() for c in categories])
