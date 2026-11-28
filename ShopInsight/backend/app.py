import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException
from config import Config
import database
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.orders import orders_bp
from routes.customers import customers_bp
from routes.products import products_bp
from routes.analytics import analytics_bp

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config: app.config.update(test_config)
    CORS(app, supports_credentials=True, origins=[app.config["FRONTEND_ORIGIN"], "http://127.0.0.1:5173"])
    app.teardown_appcontext(database.close_db)
    for bp in (auth_bp, dashboard_bp, orders_bp, customers_bp, products_bp, analytics_bp): app.register_blueprint(bp)
    with app.app_context(): database.init_users_table()

    @app.get("/api/health")
    def health(): return jsonify(status="ok")

    @app.errorhandler(HTTPException)
    def http_err(e): return jsonify(error=e.description), e.code

    @app.errorhandler(Exception)
    def any_err(e):
        app.logger.exception(e); return jsonify(error="Internal server error"), 500
    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=True)
