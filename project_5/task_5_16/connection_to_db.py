import psycopg2

try:
    # Устанавливаем соединение
    connection = psycopg2.connect(
        host="localhost",          # сервер на той же машине Colab
        port="5432",               # порт PostgreSQL по умолчанию
        user="postgres",           # POSTGRES_USER из setup_db.sh
        password="example",        # POSTGRES_PASSWORD
        database="testdb"          # POSTGRES_DB
    )
    print("Подключение к базе данных прошло успешно!")
except Exception as error:
    print(f"Ошибка при подключении: {error}")
