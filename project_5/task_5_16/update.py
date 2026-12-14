import psycopg2

connection = None
cursor = None
try:
    connection = psycopg2.connect(host="localhost", port="5432", user="postgres",
                                  password="example", database="testdb")
    cursor = connection.cursor()
    # Выполняем обновление
    cursor.execute("UPDATE courses SET credits = 5 WHERE course_id = 1;")
    # КРИТИЧЕСКИ ВАЖНО: фиксируем изменения в базе
    connection.commit()
    print("Данные успешно обновлены!")
except Exception as error:
    if connection:
        connection.rollback()   # если что-то пошло не так, отменяем всё
    print(f"Ошибка: {error}")
finally:
    if cursor is not None:
        cursor.close()
    if connection is not None:
        connection.close()
