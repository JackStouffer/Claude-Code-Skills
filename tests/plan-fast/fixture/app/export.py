import csv
import io

from app.db import fetch_rows


def build_csv(org_id):
    # Full-table scan per org; slow on large orgs.
    rows = fetch_rows(org_id)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["org_id", "n"])
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()
