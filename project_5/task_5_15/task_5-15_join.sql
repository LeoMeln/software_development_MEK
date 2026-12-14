-- Задание 1 (5-15): JOIN products и prices
SELECT p.name AS "Название товара", pr.price AS "Цена"
FROM products p
JOIN prices pr ON pr.product_id = p.id
ORDER BY p.id, pr.created_at;
