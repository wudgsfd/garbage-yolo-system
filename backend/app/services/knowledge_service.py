"""知识文章业务逻辑（管理员内容管理）。"""
from app.extensions import db
from app.models.knowledge import KnowledgeArticle


def list_all(page, page_size, keyword=None, status=None):
    query = KnowledgeArticle.query
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(db.or_(
            KnowledgeArticle.title.like(like), KnowledgeArticle.summary.like(like)))
    if status is not None and status != "":
        query = query.filter(KnowledgeArticle.status == int(status))
    total = query.count()
    articles = query.order_by(KnowledgeArticle.created_at.desc()) \
        .offset((page - 1) * page_size).limit(page_size).all()
    return [a.to_dict(detail=True) for a in articles], total


def _validate(data):
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()
    if not title:
        raise ValueError("文章标题不能为空")
    if not content:
        raise ValueError("正文内容不能为空")
    return title, content


def create(data):
    title, content = _validate(data)
    article = KnowledgeArticle(
        title=title,
        category_id=data.get("category_id"),
        cover=data.get("cover"),
        summary=(data.get("summary") or "").strip(),
        content=content,
        views=0,
        status=int(data.get("status", 1)),
    )
    db.session.add(article)
    db.session.commit()
    return article


def update(article: KnowledgeArticle, data):
    title, content = _validate(data)
    article.title = title
    article.content = content
    article.category_id = data.get("category_id")
    article.cover = data.get("cover")
    article.summary = (data.get("summary") or "").strip()
    if data.get("status") is not None:
        article.status = int(data.get("status"))
    db.session.commit()
    return article


def set_status(article: KnowledgeArticle, status: int):
    article.status = 1 if int(status) == 1 else 0
    db.session.commit()
    return article


def delete(article: KnowledgeArticle):
    db.session.delete(article)
    db.session.commit()
