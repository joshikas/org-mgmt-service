# Use official Python slim (multi-arch). Keep small for dev.
FROM python:3.11-slim

# set workdir
WORKDIR /app

# system deps (for some packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc libssl-dev libffi-dev \
  && rm -rf /var/lib/apt/lists/*

# copy requirements and install
COPY requirements.txt /app/requirements.txt
RUN python -m pip install --upgrade pip setuptools wheel
RUN pip install -r /app/requirements.txt

# copy source
COPY . /app

# expose port used by uvicorn
EXPOSE 8001

# default command
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
