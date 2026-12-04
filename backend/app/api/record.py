"""识别记录蓝图：历史列表 / 详情 / 删除。"""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.services import record_service
from app.utils.response import success, error, paginate
from app.utils.decorators import login_required

bp = Blueprint("record", __name__, url_prefix="/api/records")


def _page_args():
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("pageSize", 10))
    return max(1, page), max(1, min(page_size, 50))


@bp.get("")
@jwt_required()
@login_required
def list_records(user):
    page, page_size = _page_args()
    items, total = record_service.list_records(
        user, page, page_size,
        category_code=request.args.get("categoryCode"),
        start_date=request.args.get("startDate"),
        end_date=request.args.get("endDate"),
        keyword=request.args.get("keyword"),
    )
    return paginate(items, total, page, page_size)


@bp.get("/<int:record_id>")
@jwt_required()
@login_required
def record_detail(user, record_id):
    record = record_service.get_record(user, record_id)
    if record == "forbidden":
        return error("无权查看该记录", 403)
    if not record:
        return error("记录不存在", 404)
    return success(record.to_dict())


@bp.delete("/<int:record_id>")
@jwt_required()
@login_required
def delete_record(user, record_id):
    result = record_service.delete_record(user, record_id)
    if result == "forbidden":
        return error("无权删除该记录", 403)
    if not result:
        return error("记录不存在", 404)
    return success({}, "删除成功")
