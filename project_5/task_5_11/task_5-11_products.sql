-- task_5-11_products.sql. Задание 1: фильтрация товаров

-- 1. Категория Электроника
SELECT * FROM products WHERE lower(category) = 'электроника';

-- 2. Одежда со словом женские в названии
SELECT * FROM products
WHERE lower(category) = 'одежда' AND name ILIKE '%женские%';

-- 3. Продукты или Книги
SELECT * FROM products
WHERE lower(category) = 'продукты' OR lower(category) = 'книги';

-- 4. Всё, кроме бытовой техники
SELECT * FROM products WHERE lower(category) <> 'бытовая техника';

-- 5. Одна из трёх категорий
SELECT * FROM products
WHERE lower(category) IN ('электроника', 'одежда', 'книги');

-- 6. Электроника с Samsung либо бытовая техника
SELECT * FROM products
WHERE (lower(category) = 'электроника' AND name ILIKE '%Samsung%')
   OR lower(category) = 'бытовая техника';

-- 7. Три категории с id 1..15 без Samsung либо Книги
SELECT * FROM products
WHERE (lower(category) IN ('электроника', 'одежда', 'бытовая техника')
       AND id BETWEEN 1 AND 15
       AND name NOT ILIKE '%Samsung%')
   OR lower(category) = 'книги';
