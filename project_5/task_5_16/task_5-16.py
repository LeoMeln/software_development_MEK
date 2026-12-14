import psycopg2

conn = psycopg2.connect(
    dbname='student_task',
    user='student',
    password='student',
    host='localhost',
    port=5432,
)
cur = conn.cursor()
cur.execute("""
    SELECT p.name, p.category, pr.price
    FROM products p
    JOIN prices pr ON pr.product_id = p.id
    ORDER BY pr.price DESC
    LIMIT 5;
""")
for row in cur.fetchall():
    print(row)
cur.close()
conn.close()
