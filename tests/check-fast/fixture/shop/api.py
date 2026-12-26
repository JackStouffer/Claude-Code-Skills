from shop import checkout, customers, orders

PAGE_SIZE = 20
SORTS = {"newest": "id DESC", "oldest": "id", "total": "total_cents DESC, id"}


def _page(params):
    return max(1, int(params.get("page", 1)))


def get_orders(conn, params):
    rows = orders.list_orders(conn, int(params["customer_id"]), _page(params), PAGE_SIZE)
    return 200, [dict(row) for row in rows]


def get_customers(conn, params):
    return 200, [dict(row) for row in customers.list_customers(conn, _page(params), PAGE_SIZE)]


def search_orders(conn, params):
    order_by = SORTS.get(params.get("sort"), SORTS["newest"])
    return 200, [dict(row) for row in orders.search(conn, params.get("q", ""), order_by)]


def post_order(conn, provider, params):
    try:
        order_id = checkout.place_order(conn, provider, int(params["customer_id"]), int(params["product_id"]))
    except checkout.OutOfStock:
        return 409, {"error": "out of stock"}
    except checkout.PaymentTimeout:
        return 502, {"error": "payment provider unavailable"}
    return 201, {"id": order_id}
