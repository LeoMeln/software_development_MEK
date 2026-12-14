CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) UNIQUE,
    age INTEGER CHECK (age >= 18), -- Ограничение: только 18+
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- Авто-дата создания
);
