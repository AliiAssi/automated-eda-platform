import os

class Config:
    UPLOAD_FOLDER = os.path.join('app', 'upload')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit
