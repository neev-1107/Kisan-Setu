"""Tells Alembic which database to change and what the tables should look like."""
from alembic import context
from sqlalchemy import create_engine

from app import models  # noqa: F401  (loading this registers the tables)
from app.db import DATABASE_URL, Base

url = context.config.get_main_option("sqlalchemy.url") or DATABASE_URL

with create_engine(url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()
