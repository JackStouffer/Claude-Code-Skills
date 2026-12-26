def add_customer(conn, name):
    return conn.execute("INSERT INTO customers (name) VALUES (?)", (name,)).lastrowid


def list_customers(conn, page, size):
    return conn.execute(
        "SELECT * FROM customers ORDER BY name, id LIMIT ? OFFSET ?",
        (size, page * size),
    ).fetchall()
