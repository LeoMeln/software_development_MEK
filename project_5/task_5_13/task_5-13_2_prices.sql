-- Задание 2 (5-13): +5% для product_id <= 5 и цены < 10000
UPDATE prices
SET price = round(price * 1.05, 2)
WHERE product_id <= 5 AND price < 10000;
