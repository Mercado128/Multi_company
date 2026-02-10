from .routes import web_bp

def register_web(app):
    app.register_blueprint(web_bp)
