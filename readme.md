# install alembic

pip install alembic

# init alembic

alembic init alembic

# revision

alembic revision --autogenerate -m "add column"

# migrate

alembic upgrade head
