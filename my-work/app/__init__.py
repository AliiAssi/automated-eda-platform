import os

from flask import Flask

app = Flask(__name__)
# Set SECRET_KEY in production. Without it, sessions reset when the app restarts.
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(32)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

# Charts are saved here, then shown on the pages
os.makedirs(os.path.join(app.root_path, 'static'), exist_ok=True)

# Import and register the Blueprint
from app.routes import main
app.register_blueprint(main)
