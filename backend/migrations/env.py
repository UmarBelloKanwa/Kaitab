from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
from sqlmodel import SQLModel
import os
import sys
import importlib

# -------------------
# Setup paths
# -------------------
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # project root (backend)
APP_DIR = os.path.join(BASE_DIR, "app")
FEATURES_DIR = os.path.join(APP_DIR, "features")

sys.path.append(BASE_DIR)  # Ensure project root in sys.path

# -------------------
# Load DB URL from app.core.database
# -------------------
from app.core.database import DATABASE_URL

# -------------------
# Auto-import all models from features
# -------------------
# for root, _, files in os.walk(FEATURES_DIR):
#     for file in files:
#         if file == "models.py":
#             module_path = os.path.relpath(os.path.join(root, file), BASE_DIR)
#             module_path = module_path.replace(os.sep, ".").replace(".py", "")
#             importlib.import_module(module_path)

import glob

for path in glob.glob(f"{FEATURES_DIR}/**/models.py", recursive=True):
    module_path = (
        os.path.relpath(path, BASE_DIR).replace(os.sep, ".").replace(".py", "")
    )
    importlib.import_module(module_path)


# -------------------
# Alembic Config
# -------------------
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = SQLModel.metadata

config.set_main_option("sqlmodel.url", DATABASE_URL)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlmodel.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlmodel.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
