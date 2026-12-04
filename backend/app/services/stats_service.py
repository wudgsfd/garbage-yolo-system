"""统计看板聚合逻辑。普通用户统计本人，管理员统计全平台。"""
from datetime import datetime, timedelta
from collections import defaultdict

from app.extensions import db
from app.models.record import DetectRecord
from app.models.user import User
from app.core.categories import CATEGORY_META


def _base_query(user, admin):
    query = DetectRecord.query
    if not admin:
        query = query.filter(DetectRecord.user_id == user.id)
    return query


def overview(user, admin=False):
    query = _base_query(user, admin)
    total = query.count()
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = query.filter(DetectRecord.created_at >= today).count()
    category_count = query.filter(DetectRecord.category_code.isnot(None)) \
        .with_entities(DetectRecord.category_code).distinct().count()

    rows = query.filter(DetectRecord.confidence.isnot(None)).all()
    avg_conf = round(sum(r.confidence for r in rows) / len(rows), 3) if rows else 0
    target_total = db.session.query(
        db.func.coalesce(db.func.sum(DetectRecord.boxes_count), 0)
    ).select_from(DetectRecord).filter(DetectRecord.id.in_(query.with_entities(DetectRecord.id))).scalar() or 0

    data = {
        "totalRecords": total,
        "todayCount": today_count,
        "categoryCount": category_count,
        "avgConfidence": avg_conf,
        "targetTotal": int(target_total),
    }
    if admin:
        data["totalUsers"] = User.query.filter_by(status=1).count()
    return data


def category_pie(user, admin=False):
    query = _base_query(user, admin).filter(DetectRecord.category_code.isnot(None))
    counts = defaultdict(int)
    for r in query.all():
        counts[r.category_code] += 1
    total = sum(counts.values()) or 1
    result = []
    for meta in CATEGORY_META:
        code = meta["code"]
        count = counts.get(code, 0)
        result.append({
            "code": code,
            "name": meta["name"],
            "color": meta["color"],
            "count": count,
            "ratio": round(count / total * 100, 1),
        })
    return result


def trend(user, days=30, admin=False):
    query = _base_query(user, admin)
    start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
    rows = query.filter(DetectRecord.created_at >= start).all()
    bucket = defaultdict(int)
    for r in rows:
        key = r.created_at.strftime("%Y-%m-%d")
        bucket[key] += 1
    result = []
    for i in range(days):
        day = (start + timedelta(days=i)).strftime("%Y-%m-%d")
        result.append({"date": day, "count": bucket.get(day, 0)})
    return result


def top_items(user, admin=False):
    query = _base_query(user, admin).filter(DetectRecord.category_code.isnot(None))
    counts = defaultdict(int)
    for r in query.all():
        counts[r.category_name or r.category_code] += 1
    return [{"categoryName": k, "count": v} for k, v in
            sorted(counts.items(), key=lambda x: x[1], reverse=True)]


def confidence_buckets(user, admin=False):
    """置信度区间分布：[0.6,0.7)、[0.7,0.8)、[0.8,0.9)、[0.9,1.0]。"""
    query = _base_query(user, admin).filter(DetectRecord.confidence.isnot(None))
    buckets = [("0.6以下", 0, 0.6), ("0.6-0.7", 0.6, 0.7), ("0.7-0.8", 0.7, 0.8),
               ("0.8-0.9", 0.8, 0.9), ("0.9以上", 0.9, 1.01)]
    counts = {label: 0 for label, _, _ in buckets}
    for r in query.all():
        for label, lo, hi in buckets:
            if lo <= r.confidence < hi:
                counts[label] += 1
                break
    return [{"range": label, "count": counts[label]} for label, _, _ in buckets]


def source_pie(user, admin=False):
    """来源占比：本地上传 / 摄像头。"""
    query = _base_query(user, admin)
    counts = defaultdict(int)
    for r in query.all():
        counts["camera" if r.source == "camera" else "upload"] += 1
    total = sum(counts.values()) or 1
    return [
        {"code": "upload", "name": "本地上传", "color": "#2E9E5B", "count": counts["upload"],
         "ratio": round(counts["upload"] / total * 100, 1)},
        {"code": "camera", "name": "摄像头识别", "color": "#3B82F6", "count": counts["camera"],
         "ratio": round(counts["camera"] / total * 100, 1)},
    ]


def trend_by_category(user, days=30, admin=False):
    """近 N 日各分类每日数量（堆叠柱状图）。"""
    query = _base_query(user, admin)
    start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
    rows = query.filter(DetectRecord.created_at >= start).all()
    # bucket[date][code] = count
    bucket = defaultdict(lambda: defaultdict(int))
    for r in rows:
        bucket[r.created_at.strftime("%Y-%m-%d")][r.category_code] += 1
    dates, series = [], {m["code"]: [] for m in CATEGORY_META}
    for i in range(days):
        day = (start + timedelta(days=i)).strftime("%Y-%m-%d")
        dates.append(day)
        for meta in CATEGORY_META:
            series[meta["code"]].append(bucket[day].get(meta["code"], 0))
    return {"dates": dates, "categories": CATEGORY_META, "series": series}


def recent_records(user, admin=False, limit=6):
    """最近识别记录（看板侧栏）。"""
    query = _base_query(user, admin)
    rows = query.order_by(DetectRecord.created_at.desc()).limit(limit).all()
    return [r.to_dict() for r in rows]


def user_rank(admin=False, limit=5):
    """管理员：识别数 Top 用户排行。普通用户不返回。"""
    if not admin:
        return []
    rows = db.session.query(
        DetectRecord.user_id, db.func.count(DetectRecord.id).label("cnt")
    ).group_by(DetectRecord.user_id).order_by(db.desc("cnt")).limit(limit).all()
    result = []
    for user_id, cnt in rows:
        u = db.session.get(User, user_id)
        if u:
            result.append({"username": u.nickname or u.username, "count": cnt})
    return result
