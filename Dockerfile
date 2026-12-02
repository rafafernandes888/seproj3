# Imagem da aplicação (Flask). O compose.yaml usa este ficheiro no serviço "app".
FROM python:3.13-slim

WORKDIR /app

# Primeiro só as dependências: assim o Docker não as reinstala sempre que muda o código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["python", "app.py"]
