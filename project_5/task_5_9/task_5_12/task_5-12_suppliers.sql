-- task_5-12_suppliers.sql. Задание 2: поставщики по товарам
SELECT product_id, count(*) AS supplier_count
FROM suppliers
GROUP BY product_id
ORDER BY product_id;
