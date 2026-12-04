"""识别记录业务逻辑。"""
from datetime import datetime, timedelta

from app.extensions import db
from app.models.record import DetectRecord


def _apply_filter(query, user, category_code, start_date, end_date, keyword, admin=False):
    if not admin:
        query = query.filter(DetectRecord.user_id == user.id)
    if category_code:
        query = query.filter(DetectRecord.category_code == category_code)
    if start_date:
        query = query.filter(DetectRecord.created_at >= _parse_date(start_date, True))
    if end_date:
        query = query.filter(DetectRecord.created_at < _parse_date(end_date, False))
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(
            db.or_(DetectRecord.image_name.like(like), DetectRecord.category_name.like(like))
        )
    return query


def _parse_date(s, start_of_day):
    fmt = "%Y-%m-%d %H:%M:%S"
    try:
        dt = datetime.strptime(s[:10], "%Y-%m-%d")
        return dt if start_of_day else dt + timedelta(days=1)
    except ValueError:
        return datetime.now()


def list_records(user, page, page_size, category_code=None, start_date=None,
                 end_date=None, keyword=None, admin=False):
    query = DetectRecord.query
    query = _apply_filter(query, user, category_code, start_date, end_date, keyword, admin)
    total = query.count()
    records = query.order_by(DetectRecord.created_at.desc()) \
        .offset((page - 1) * page_size).limit(page_size).all()
    items = [r.to_dict() for r in records]
    return items, total


def get_record(user, record_id, admin=False):
    record = db.session.get(DetectRecord, record_id)
    if not record:
        return None
    if not admin and record.user_id != user.id:
        return "forbidden"
    return record


def delete_record(user, record_id, admin=False) -> bool:
    record = db.session.get(DetectRecord, record_id)
    if not record:
        return False
    if not admin and record.user_id != user.id:
        return "forbidden"
    # 尽力清理图片文件，缺失不报错
    _remove_file_if_exists(record.image_url)
    _remove_file_if_exists(record.result_url)
    db.session.delete(record)
    db.session.commit()
    return True


def _remove_file_if_exists(url_path: str):
    if not url_path:
        return
    from app.config import Config
    rel = url_path.replace("/uploads/", "", 1)
    abs_path = Config.UPLOAD_DIR / rel
    try:
        if abs_path.exists():
            abs_path.unlink()
    except OSError:
        pass
