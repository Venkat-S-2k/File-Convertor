FROM python:3.11-slim
WORKDIR /app

#System Dependecies
RUN apt-get update && apt-get install -y \
    poppler-utils \
    tesseract-ocr \
    tesseract-ocr-eng \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

#Python Dependecies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt 

COPY file_converter.py /app/
RUN mkdir -p /app/input /app/output
VOLUME ["/app/input", "/app/output"]
CMD ["python", "file_converter.py"]