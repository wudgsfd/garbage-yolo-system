"""知识库蓝图（公开浏览）。"""
from flask import Blueprint, request

from app.extensions import db
from app.models.knowledge import KnowledgeArticle
from app.utils.response import success, error, paginate

bp = Blueprint("knowledge", __name__, url_prefix="/api/knowledge")


@bp.get("")
def list_articles():
    page = max(1, int(request.args.get("page", 1)))
    page_size = max(1, min(int(request.args.get("pageSize", 9)), 50))
    category_code = request.args.get("categoryCode")
    keyword = request.args.get("keyword")

    query = KnowledgeArticle.query.filter_by(status=1)
    if category_code:
        query = query.join(KnowledgeArticle.category).filter_by(code=category_code)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(db.or_(
            KnowledgeArticle.title.like(like), KnowledgeArticle.summary.like(like)))

    total = query.count()
    articles = query.order_by(KnowledgeArticle.created_at.desc()) \
        .offset((page - 1) * page_size).limit(page_size).all()
    return paginate([a.to_dict() for a in articles], total, page, page_size)


@bp.get("/<int:article_id>")
def article_detail(article_id):
    article = db.session.get(KnowledgeArticle, article_id)
    if not article or article.status != 1:
        return error("文章不存在或已下架", 404)
    article.views = (article.views or 0) + 1
    db.session.commit()
    return success(article.to_dict(detail=True))
