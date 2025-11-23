# Base image for your application
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Cloud Run exposes the port from this environment variable
ENV PORT 8000

# Command to run the application
CMD ["fastapi", "run", "app/main.py"]