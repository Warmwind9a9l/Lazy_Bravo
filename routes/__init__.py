# routes/__init__.py
from routes.projects import projects_bp
from routes.tasks import tasks_bp
from routes.tags import tags_bp
from routes.files import files_bp
from routes.auto import auto_bp
from routes.dify import dify_bp
from routes.settings import settings_bp

def register_blueprints(app):
    app.register_blueprint(projects_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(auto_bp)
    app.register_blueprint(dify_bp)
    app.register_blueprint(settings_bp)