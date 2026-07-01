# База
FROM python:3.11-slim

# Рабочая папка
WORKDIR /usr/SMS/databaseAPI

# Копирование всех файлов в контейнер 
COPY . .

# Установка зависимостей
RUN pip install -r requirements.txt

# Занять порт
EXPOSE 8003

# Старт приложения
CMD [ "python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]

