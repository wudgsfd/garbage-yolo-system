"""统计看板蓝图。"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.services import stats_service
from app.utils.response import success
from app.utils.decorators import login_required

bp = Blueprint("stats", __name__, url_prefix="/api/stats")


@bp.get("/overview")
@jwt_required()
@login_required
def overview(user):
    return success(stats_service.overview(user, admin=(user.role == "admin")))


@bp.get("/category-pie")
@jwt_required()
@login_required
def category_pie(user):
    return success(stats_service.category_pie(user, admin=(user.role == "admin")))


@bp.get("/trend")
@jwt_required()
@login_required
def trend(user):
    days = int(request.args.get("days", 30))
    days = max(7, min(days, 90))
    return success(stats_service.trend(user, days, admin=(user.role == "admin")))


@bp.get("/top-items")
@jwt_required()
@login_required
def top_items(user):
    return success(stats_service.top_items(user, admin=(user.role == "admin")))


@bp.get("/confidence-buckets")
@jwt_required()
@login_required
def confidence_buckets(user):
    return success(stats_service.confidence_buckets(user, admin=(user.role == "admin")))


@bp.get("/source-pie")
@jwt_required()
@login_required
def source_pie(user):
    return success(stats_service.source_pie(user, admin=(user.role == "admin")))


@bp.get("/trend-by-category")
@jwt_required()
@login_required
def trend_by_category(user):
    days = int(request.args.get("days", 30))
    days = max(7, min(days, 90))
    return success(stats_service.trend_by_category(user, days, admin=(user.role == "admin")))


@bp.get("/recent")
@jwt_required()
@login_required
def recent_records(user):
    return success(stats_service.recent_records(user, admin=(user.role == "admin")))


@bp.get("/user-rank")
@jwt_required()
@login_required
def user_rank(user):
    return success(stats_service.user_rank(admin=(user.role == "admin")))
