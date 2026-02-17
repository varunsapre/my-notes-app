

# ----------- Single Stage Build & Run -----------
FROM python:3.14-slim

WORKDIR /app

# Install system dependencies for sqlite3 and build tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libsqlite3-dev \
    libsqlite3-0 \
    && rm -rf /var/lib/apt/lists/*


# Install pip and project dependencies
RUN pip3 install --upgrade pip

# Copy project files
COPY . /app/


# Install Python dependencies from requirements.txt
COPY requirements.txt /app/requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

# Expose the port FastAPI will run on
EXPOSE 8000

# Run the app (main.py), allowing --port to be overridden at runtime
CMD ["python3", "main.py", "--port", "8000"]
