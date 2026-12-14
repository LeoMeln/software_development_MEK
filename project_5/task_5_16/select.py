import psycopg2

try:
    connection = psycopg2.connect(host="localhost", port="5432", user="postgres",
                                  password="example", database="testdb")
    cursor = connection.cursor()
    # 1. Выполняем запрос
    cursor.execute("SELECT first_name, last_name FROM students;")
    # 2. Извлекаем все строки
    students = cursor.fetchall()
    for student in students:
        print(f"Студент: {student[0]} {student[1]}")
    # Не забываем закрыть курсор
    cursor.close()
    connection.close()
except Exception as error:
    print(f"Ошибка при подключении: {error}")
