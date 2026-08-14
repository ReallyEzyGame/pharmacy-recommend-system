FROM python:3.14-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy all application files
COPY . .

# Grand execution rights to the shell script
RUN chmod +x start.sh

EXPOSE 8001

CMD ["./start.sh"]
