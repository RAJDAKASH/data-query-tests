"""A small query layer that reads SQLite, Parquet and CSV files in place."""

from pathlib import Path

import duckdb


class QueryLayer:
    """Exposes three separate sources as `customers`, `orders` and `regions`.

    Only views are created, so every query reads the source files again.
    """

    def __init__(self, crm_db: Path, orders_parquet: Path, regions_csv: Path):
        self.con = duckdb.connect()
        self.con.execute("INSTALL sqlite; LOAD sqlite;")
        self.con.execute(f"ATTACH '{_quote(crm_db)}' AS crm (TYPE sqlite, READ_ONLY)")
        self.con.execute("CREATE VIEW customers AS SELECT id, name, region_code FROM crm.customers")
        self.con.execute(
            "CREATE VIEW orders AS SELECT order_id, customer_id, amount, ordered_at "
            f"FROM read_parquet('{_quote(orders_parquet)}')"
        )
        self.con.execute(
            "CREATE VIEW regions AS SELECT code, label "
            f"FROM read_csv('{_quote(regions_csv)}', header = true, all_varchar = true)"
        )

    def query(self, sql: str, params: list | None = None) -> list[tuple]:
        return self.con.execute(sql, params or []).fetchall()

    def explain(self, sql: str) -> str:
        return self.con.execute(f"EXPLAIN {sql}").fetchall()[0][1]

    def close(self) -> None:
        self.con.close()


def _quote(path: Path) -> str:
    return str(path).replace("'", "''")
