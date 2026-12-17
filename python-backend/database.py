import psycopg

from psycopg.rows import dict_row

import config


def get_connection():
    """Создаёт подключение к базе данных PostgreSQL."""

    connection = psycopg.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        row_factory=dict_row,
        connect_timeout=5
    )

    return connection