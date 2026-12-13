"""Regression tests for the submitted-SQL safety guard in execute_query.

These cover the RLS-identity bypass flagged in MSRC review of VULN-219685: a
caller could smuggle `set_config('app.current_rls_user_id', ...)` into a CTE to
replace the verified identity mid-query (a READ ONLY transaction does not block
set_config), and read other stores. The guard must reject any submitted query
that touches session/GUC state while still accepting ordinary read-only SELECTs.

No database is required: execute_query runs the guard and returns its error
before acquiring a connection, so the bypass case is fully exercised offline.
"""

import asyncio
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp_server.sales_analysis_postgres import (  # noqa: E402
    PostgreSQLSchemaProvider,
    _is_read_only_query,
    _mutates_session_state,
)

ADMIN_UUID = "00000000-0000-0000-0000-000000000000"
SEATTLE_UUID = "f47ac10b-58cc-4372-a567-0e02b2c3d479"

# The exact bypass from the review: reset the verified identity to the all-store
# value inside a CTE, then read another store's customers in the same statement.
MALICIOUS_CTE = (
    "WITH x AS (SELECT set_config('app.current_rls_user_id', "
    f"'{ADMIN_UUID}', true)) SELECT * FROM retail.customers"
)
# Same attack via the schema-qualified function name.
MALICIOUS_QUALIFIED = (
    "WITH x AS (SELECT pg_catalog.set_config('app.current_rls_user_id', "
    f"'{ADMIN_UUID}', true)) SELECT * FROM retail.customers"
)
NORMAL_SELECT = "SELECT store_id, store_name FROM retail.stores ORDER BY store_id"


def _gate_allows(sql: str) -> bool:
    """Mirror the gate execute_query applies before running a query."""
    return _is_read_only_query(sql) and not _mutates_session_state(sql)


def test_set_config_cte_is_blocked_by_gate():
    assert _mutates_session_state(MALICIOUS_CTE) is True
    assert _gate_allows(MALICIOUS_CTE) is False


def test_schema_qualified_set_config_is_blocked_by_gate():
    assert _mutates_session_state(MALICIOUS_QUALIFIED) is True
    assert _gate_allows(MALICIOUS_QUALIFIED) is False


def test_normal_select_passes_gate():
    assert _is_read_only_query(NORMAL_SELECT) is True
    assert _mutates_session_state(NORMAL_SELECT) is False
    assert _gate_allows(NORMAL_SELECT) is True


def test_execute_query_rejects_set_config_before_touching_db():
    provider = PostgreSQLSchemaProvider()  # no pool created on purpose
    result = asyncio.run(provider.execute_query(MALICIOUS_CTE, rls_user_id=SEATTLE_UUID))
    payload = json.loads(result)
    assert "err" in payload
    assert "set_config" in payload["err"]
    assert payload["n"] == 0
    # The query never reached the database; a connection error would read
    # differently, proving the identity could not be forged.
    assert "connection pool" not in payload["err"]


def test_execute_query_lets_normal_select_past_the_gate():
    provider = PostgreSQLSchemaProvider()  # no pool, so execution fails later
    result = asyncio.run(provider.execute_query(NORMAL_SELECT, rls_user_id=SEATTLE_UUID))
    payload = json.loads(result)
    # A normal SELECT is not rejected by the guard. With no pool it fails at
    # connection time instead, which is a different error than the guard's.
    err = payload.get("err", "")
    assert "set_config" not in err
    assert "read-only SELECT/WITH" not in err


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("All query-guard regression tests passed.")
