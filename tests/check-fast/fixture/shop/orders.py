def list_orders(conn, customer_id, page, size):
    return conn.execute(
        "SELECT * FROM orders WHERE customer_id = ? ORDER BY id LIMIT ? OFFSET ?",
        (customer_id, size, page * size),
    ).fetchall()


def search(conn, text, order_by):
    return conn.execute(
        f"SELECT * FROM orders WHERE note LIKE ? ORDER BY {order_by}",
        (f"%{text}%",),
    ).fetchall()
