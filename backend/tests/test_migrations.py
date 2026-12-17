from alembic import command
from alembic.config import Config


def test_migrations_match_models(tmp_path):
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{tmp_path}/test.db")
    command.upgrade(cfg, "head")     # build all tables from an empty database
    command.check(cfg)               # fails if models.py changed without a migration
    command.downgrade(cfg, "base")   # and check we can undo
