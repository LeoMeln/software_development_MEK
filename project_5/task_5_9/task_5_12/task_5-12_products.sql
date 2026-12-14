-- task_5-12_products.sql. Задание 1: группировка по категориям

-- 1. Количество товаров по категориям
SELECT category, count(*) AS product_count
FROM products
GROUP BY category;

-- 2. То же, по убыванию количества
SELECT category, count(*) AS product_count
FROM products
GROUP BY category
ORDER BY product_count DESC, category;
