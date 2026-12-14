-- Задание 1 (5-13): +10% к ценам меньше 1000
UPDATE prices
SET price = round(price * 1.10, 2)
WHERE price < 1000;
