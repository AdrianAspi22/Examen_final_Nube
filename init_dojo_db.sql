CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    current_belt VARCHAR(50) NOT NULL
);

CREATE TABLE promotions (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    new_belt VARCHAR(50) NOT NULL,
    promotion_date DATE NOT NULL
);
