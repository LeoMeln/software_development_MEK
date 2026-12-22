# -*- coding: utf-8 -*-
"""task_6-18.py — задание 1 страницы 6-18: описательная статистика по ценам."""

import psycopg2
import pandas as pd

DB = dict(host="localhost", port="5432",
          user="student", password="student", database="student_task")

# 1-2. Подключение и JOIN prices + products -> DataFrame
conn = None
try:
    conn = psycopg2.connect(**DB)
    print("Подключение установлено:", DB["database"])
    df = pd.read_sql("""
        SELECT p.id AS product_id,
               p.name AS product_name,
               p.category,
               pr.price,
               pr.created_at
        FROM prices pr
        JOIN products p ON pr.product_id = p.id
        ORDER BY p.id, pr.created_at
    """, conn)
finally:
    if conn is not None:
        conn.close()
        print("Соединение закрыто")

df["price"] = df["price"].astype(float)   # NUMERIC приходит как Decimal
print(f"Записей: {len(df)} | товаров: {df['product_id'].nunique()} | "
      f"категорий: {df['category'].nunique()}")
print(df.head(10).to_string(index=False))

s = df["price"]

# 3. Основные показатели
print("\n=== 3. Показатели по столбцу price ===")
metrics = {
    "Среднее": s.mean(),
    "Медиана": s.median(),
    "Ст. отклонение": s.std(),      # выборочное, ddof=1
    "Минимум": s.min(),
    "Максимум": s.max(),
}
for name, val in metrics.items():
    print(f"{name:<16}{val:>14,.2f} руб.")

# 4. Квартили, IQR и товары дороже Q3
q1, q2, q3 = s.quantile([0.25, 0.50, 0.75])
iqr = q3 - q1
print("\n=== 4. Квартили и межквартильный размах ===")
for name, val in [("Q1 (25%)", q1), ("Q2 (медиана)", q2), ("Q3 (75%)", q3), ("IQR", iqr)]:
    print(f"{name:<16}{val:>14,.2f} руб.")

above_q3 = (df[df["price"] > q3][["product_name", "category", "price"]]
            .drop_duplicates("product_name")
            .sort_values("price", ascending=False))
print(f"\nТоваров с ценой выше Q3: {len(above_q3)}")
print(above_q3.to_string(index=False))

# 5. Группировка по категориям
by_cat = (df.groupby("category")
            .agg(price_records=("price", "count"),
                 mean_price=("price", "mean"),
                 median_price=("price", "median"),
                 std_price=("price", "std"))
            .round(2)
            .sort_values("mean_price", ascending=False))
print("\n=== 5. Статистика по категориям (по убыванию средней цены) ===")
print(by_cat.to_string())

# 6. Разброс цен внутри товара, топ-5
spread = (df.groupby("product_name")
            .agg(category=("category", "first"),
                 min_price=("price", "min"),
                 max_price=("price", "max")))
spread["difference"] = spread["max_price"] - spread["min_price"]
spread = spread.sort_values("difference", ascending=False).round(2)
print("\n=== 6. Пять товаров с наибольшим разбросом цен ===")
print(spread.head(5).to_string())
