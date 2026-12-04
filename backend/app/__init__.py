"""Flask 应用工厂：注册扩展、蓝图、静态目录与全局异常处理。"""
from flask import Flask, send_from_directory, jsonify
from flask_jwt_extended import JWTManager

from app.config import Config
from app.extensions import db, jwt, cors


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    Config.ensure_dirs()

    # 扩展初始化
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # 注册蓝图
    from app.api import auth, detect, record, category, knowledge, stats, admin
    app.register_blueprint(auth.bp)
    app.register_blueprint(detect.bp)
    app.register_blueprint(record.bp)
    app.register_blueprint(category.bp)
    app.register_blueprint(knowledge.bp)
    app.register_blueprint(stats.bp)
    app.register_blueprint(admin.bp)

    # 暴露上传目录
    @app.route("/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(Config.UPLOAD_DIR, filename)

    # 健康检查
    @app.get("/api/health")
    def health():
        return jsonify({"code": 200, "message": "ok", "data": {"status": "up"}})

    # JWT 未登录 / 失效回调
    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({"code": 401, "message": "未登录或登录已失效", "data": None}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({"code": 401, "message": "登录凭证无效", "data": None}), 401

    # 全局异常兜底，不向前端泄漏堆栈
    @app.errorhandler(Exception)
    def handle_exception(e):
        app.logger.exception(e)
        return jsonify({"code": 500, "message": "服务器内部错误", "data": None}), 500

    # 建表（首次启动自动创建，种子由 scripts/init_db.py 写入）
    with app.app_context():
        db.create_all()

    return app
