from flask import Flask

app = Flask(__name__)
app.secret_key = 'secret_key_here'  # Replace with a secure key
app.config['UPLOAD_FOLDER'] = 'app/upload'
# Import and register the Blueprint
from app.routes import main
app.register_blueprint(main)
