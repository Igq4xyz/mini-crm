"""Configuración leída del entorno."""

import os
from datetime import timedelta

from sqlalchemy import URL

PAGE_SIZE = 5
SESSION_IDLE = timedelta(hours=8)
SESSION_MAX = timedelta(hours=24)
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 200
USERNAME = "jefe"


def database_url() -> URL:
    return URL.create(
        "postgresql+psycopg",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        database=os.environ["DB_NAME"],
    )
