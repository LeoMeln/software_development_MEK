
-- 1. Количество записей о ценах на товар
SELECT product_id, count(*) AS price_count
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 2. Средняя цена товара
SELECT product_id, round(avg(price), 2) AS avg_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 3. Минимальная цена товара
SELECT product_id, min(price) AS min_price
FROM prices
GROUP BY product_id
ORDER BY product_id;

-- 4. Максимальная цена товара
SELECT product_id, max(price) AS max_price
FROM prices
GROUP BY product_id
ORDER BY product_id;
