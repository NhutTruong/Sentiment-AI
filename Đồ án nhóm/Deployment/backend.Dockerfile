FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --upgrade pip && pip install -r requirements.txt
# Copy application files
COPY . .
EXPOSE 8000
# Run the backend entrypoint from the backend folder
CMD ["python", "backend/app_api.py"]
