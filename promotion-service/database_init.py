def init_dojo_schema(conn):
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            current_belt VARCHAR(50) NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS promotions (
            id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES students(id),
            new_belt VARCHAR(50) NOT NULL,
            promotion_date DATE NOT NULL
        )
    """)

    conn.commit()
    cur.close()
