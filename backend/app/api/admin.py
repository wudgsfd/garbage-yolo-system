"""管理员模块蓝图：用户管理 / 全局记录管理。"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models.user import User
from app.models.knowledge import KnowledgeArticle
from app.services import user_service, record_service, knowledge_service
from app.utils.response import success, error, paginate
from app.utils.decorators import admin_required

bp = Blueprint("admin", __name__, url_prefix="/api/admin")


# ===== 用户管理 =====

@bp.get("/users")
@jwt_required()
@admin_required
def list_users(admin):
    page = max(1, int(request.args.get("page", 1)))
    page_size = max(1, min(int(request.args.get("pageSize", 10)), 50))
    items, total = user_service.list_users(
        page, page_size,
        keyword=request.args.get("keyword"),
        status=request.args.get("status"),
    )
    return paginate(items, total, page, page_size)


@bp.put("/users/<int:user_id>/status")
@jwt_required()
@admin_required
def set_status(admin, user_id):
    target = db.session.get(User, user_id)
    if not target:
        return error("用户不存在", 404)
    data = request.get_json(silent=True) or {}
    target = user_service.set_user_status(target, data.get("status", 1))
    return success(target.to_dict(include_stats=True), "状态已更新")


@bp.put("/users/<int:user_id>/role")
@jwt_required()
@admin_required
def set_role(admin, user_id):
    target = db.session.get(User, user_id)
    if not target:
        return error("用户不存在", 404)
    data = request.get_json(silent=True) or {}
    try:
        target = user_service.set_user_role(admin, target, data.get("role"))
    except ValueError as e:
        return error(str(e), 400)
    return success(target.to_dict(include_stats=True), "角色已更新")


# ===== 全局记录 =====

@bp.get("/records")
@jwt_required()
@admin_required
def list_all_records(admin):
    page = max(1, int(request.args.get("page", 1)))
    page_size = max(1, min(int(request.args.get("pageSize", 10)), 50))
    items, total = record_service.list_records(
        admin, page, page_size,
        category_code=request.args.get("categoryCode"),
        start_date=request.args.get("startDate"),
        end_date=request.args.get("endDate"),
        keyword=request.args.get("keyword"),
        admin=True,
    )
    return paginate(items, total, page, page_size)


@bp.delete("/records/<int:record_id>")
@jwt_required()
@admin_required
def delete_record(admin, record_id):
    result = record_service.delete_record(admin, record_id, admin=True)
    if not result:
        return error("记录不存在", 404)
    return success({}, "删除成功")


# ===== 内容管理：知识文章 =====

@bp.get("/articles")
@jwt_required()
@admin_required
def list_articles(admin):
    page = max(1, int(request.args.get("page", 1)))
    page_size = max(1, min(int(request.args.get("pageSize", 10)), 50))
    items, total = knowledge_service.list_all(
        page, page_size,
        keyword=request.args.get("keyword"),
        status=request.args.get("status"),
    )
    return paginate(items, total, page, page_size)


@bp.post("/articles")
@jwt_required()
@admin_required
def create_article(admin):
    data = request.get_json(silent=True) or {}
    try:
        article = knowledge_service.create(data)
    except ValueError as e:
        return error(str(e), 400)
    return success(article.to_dict(detail=True), "文章已发布")


@bp.put("/articles/<int:article_id>")
@jwt_required()
@admin_required
def update_article(admin, article_id):
    article = db.session.get(KnowledgeArticle, article_id)
    if not article:
        return error("文章不存在", 404)
    data = request.get_json(silent=True) or {}
    try:
        article = knowledge_service.update(article, data)
    except ValueError as e:
        return error(str(e), 400)
    return success(article.to_dict(detail=True), "文章已更新")


@bp.put("/articles/<int:article_id>/status")
@jwt_required()
@admin_required
def set_article_status(admin, article_id):
    article = db.session.get(KnowledgeArticle, article_id)
    if not article:
        return error("文章不存在", 404)
    data = request.get_json(silent=True) or {}
    article = knowledge_service.set_status(article, data.get("status", 1))
    return success(article.to_dict(detail=True), "状态已更新")


@bp.delete("/articles/<int:article_id>")
@jwt_required()
@admin_required
def delete_article(admin, article_id):
    article = db.session.get(KnowledgeArticle, article_id)
    if not article:
        return error("文章不存在", 404)
    knowledge_service.delete(article)
    return success({}, "删除成功")
