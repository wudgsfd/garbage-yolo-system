"""统一响应封装。"""
from flask import jsonify


def success(data=None, message="success", code=200):
    return jsonify({"code": code, "message": message, "data": data}), 200


def paginate(items, total, page, page_size):
    return success({
        "list": items,
        "total": total,
        "page": page,
        "pageSize": page_size,
    })


def error(message="参数错误", code=400, data=None):
    return jsonify({"code": code, "message": message, "data": data}), _http_status(code)


def _http_status(code):
    """业务错误码到 HTTP 状态码的映射。"""
    mapping = {400: 400, 401: 401, 403: 403, 404: 404, 500: 500}
    return mapping.get(code, 200)
