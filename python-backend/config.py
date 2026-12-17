import os

from dotenv import load_dotenv


load_dotenv()


# Настройки подключения к базе данных
DB_HOST = os.environ["DB_HOST"]
DB_PORT = int(os.environ["DB_PORT"])
DB_NAME = os.environ["DB_NAME"]
DB_USER = os.environ["DB_USER"]
DB_PASSWORD = os.environ["DB_PASSWORD"]


# Секретный ключ приложения
SECRET_KEY = os.environ["SECRET_KEY"]


# Настройки загрузки изображений
UPLOAD_FOLDER = "/app/uploads"
MAX_IMAGE_SIZE = 2 * 1024 * 1024

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}