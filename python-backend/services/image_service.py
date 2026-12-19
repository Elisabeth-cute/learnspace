from pathlib import Path
from uuid import uuid4

from PIL import Image, UnidentifiedImageError

import config


def save_image(file):
    """Проверяет и сохраняет изображение урока."""

    if file is None or not file.filename:
        return None

    # Проверка расширения файла
    extension = Path(file.filename).suffix.lower().lstrip(".")

    if extension not in config.ALLOWED_EXTENSIONS:
        raise ValueError("Допустимые форматы: JPG, PNG, WebP")

    # Проверка размера файла
    file.stream.seek(0, 2)
    file_size = file.stream.tell()
    file.stream.seek(0)

    if file_size > config.MAX_IMAGE_SIZE:
        raise ValueError("Размер изображения не должен превышать 2 МБ")

    formats = {
        "jpg": "JPEG",
        "jpeg": "JPEG",
        "png": "PNG",
        "webp": "WEBP"
    }

    # Проверка содержимого изображения
    try:
        with Image.open(file.stream) as image:

            if image.format != formats[extension]:
                raise ValueError("Формат файла не соответствует расширению")

            if image.width * image.height > 16000000:
                raise ValueError("Слишком большое разрешение изображения")

            image.load()
            prepared_image = image.copy()

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ValueError("Некорректное изображение")

    # Создание уникального имени
    filename = f"{uuid4().hex}.{extension}"

    upload_folder = Path(config.UPLOAD_FOLDER)
    upload_folder.mkdir(parents=True, exist_ok=True)

    filepath = upload_folder / filename

    # Повторное сохранение проверенного изображения
    try:
        prepared_image.save(filepath, format=formats[extension])
    except OSError:
        filepath.unlink(missing_ok=True)
        raise ValueError("Не удалось сохранить изображение")

    return filename


def delete_image(filename):
    """Удаляет изображение из хранилища."""

    if not filename:
        return

    if Path(filename).name != filename:
        return

    filepath = Path(config.UPLOAD_FOLDER) / filename

    filepath.unlink(missing_ok=True)