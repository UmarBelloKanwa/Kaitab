alembic revision --autogenerate -m "Add new strucure"
alembic upgrade head

cloud-sql-proxy INSTANCE_CONNECTION_NAME # To run DB

# To install the package in development editable mode, use the following command:
pip install -e /home/umar/Projects/feedple-sdk/sdk-python