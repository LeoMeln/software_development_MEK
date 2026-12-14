-- 1. Пять самых дорогих записей
SELECT * FROM prices ORDER BY price DESC, id LIMIT 5;

-- 2. Десять последних добавленных записей
SELECT * FROM prices ORDER BY created_at DESC, id DESC LIMIT 10;

-- 3. Десять самых дешёвых цен
SELECT * FROM prices ORDER BY price ASC, id LIMIT 10;

-- 4. Пропустить 20 самых дорогих, показать следующие 10
SELECT * FROM prices ORDER BY price DESC, id LIMIT 10 OFFSET 20;
