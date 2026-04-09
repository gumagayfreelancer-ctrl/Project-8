# Architectural Patterns

Patterns that appear across multiple files in this codebase. Follow these when extending the project.

---

## 1. Dependency Injection via Constructor

All domain classes receive a `ShopifyClient` instance through their constructor and store it as `self.client`. No globals, no module-level state.

- `shopify/products.py:5-6`
- `shopify/orders.py:5-6`
- `shopify/customers.py:5-6`
- `shopify/webhooks.py:10-12`

**Wired up in** `main.py:11-14`. Each domain class gets the same `client` instance.

**Why it matters:** Makes each domain class independently testable — pass a mock client instead of a real one. Keeps the HTTP session (connection pool, auth headers) in one place.

---

## 2. HTTP Layer: Single Choke Point

All HTTP traffic flows through `ShopifyClient._request()` (`shopify/client.py:39-50`). The four public wrappers (`get`, `post`, `put`, `delete` at `client.py:52-62`) are thin — they just map keyword arguments and call `_request`.

Domain classes never call `requests` directly. They only call `self.client.get/post/put/delete`.

**Consequence:** Rate limiting, retry logic, error handling, and auth are all handled in one place. Adding a new HTTP behavior (e.g., logging, backoff) only requires changing `_request`.

---

## 3. Rate Limit Retry

`ShopifyClient._request()` (`client.py:39-50`) retries once on HTTP 429. It reads the `Retry-After` header (defaults to 2.0 seconds), sleeps, then retries. If the retry also 429s, it raises `ShopifyError(429, ...)`.

Only one retry — intentional. Avoids infinite loops in production.

---

## 4. Custom Exception: ShopifyError

Defined at `shopify/client.py:9-15`. Carries both `status_code` and `response_body` as attributes, so callers can inspect the HTTP status without parsing the message string.

Raised exclusively inside `_request()`. Domain classes do not catch or re-raise it — they let it propagate.

`main.py` catches `ShopifyError` per domain block (`main.py:21-63`) so one failing domain doesn't abort the others.

---

## 5. Environment Config: Load Once, Validate Early

`load_dotenv()` is called at module import time in `shopify/client.py:6` — before any class is instantiated. `ShopifyClient.__init__` then reads env vars and raises `ValueError` immediately if `SHOPIFY_ACCESS_TOKEN` is missing or is still the placeholder value (`client.py:25-29`).

`main.py:5-9` catches `ValueError` at startup and exits cleanly with a human-readable message.

**Pattern:** Fail fast with a clear message rather than failing later with a confusing `KeyError` or `401`.

---

## 6. Payload Wrapping (POST and PUT)

Shopify's API requires request bodies to be wrapped under the resource name. Every `post` and `put` call in domain classes wraps its data dict:

- `shopify/products.py:19` — `{"product": product_data}`
- `shopify/products.py:23` — `{"product": product_data}`
- `shopify/orders.py:30` — `{"order": order_data}`
- `shopify/customers.py:53` — `{"customer": customer_data}`
- `shopify/webhooks.py:36-38` — `{"webhook": {...}}`

`GET` responses are similarly nested — callers use `.get("products", [])`, `.get("orders", [])`, etc.

---

## 7. Limit Capping

Every `list()` method caps the `limit` parameter at 250 (Shopify's API maximum) using `min(limit, 250)`:

- `shopify/products.py:10`
- `shopify/orders.py:13`
- `shopify/customers.py:12`

Default limit is 50. Pass `limit=250` to get the maximum page size. Pagination beyond the first page requires parsing the `Link` response header (cursor-based, not implemented yet).

---

## 8. Domain Class Method Naming

All domain classes follow the same method vocabulary:

| Method | What it does |
|---|---|
| `list(**filters)` | Paginated collection query with optional filter kwargs |
| `get(id)` | Fetch one resource by ID |
| `create(data)` | POST a new resource |
| `update(id, data)` | PUT changes to an existing resource |
| `delete(id)` | DELETE a resource |
| `count(**filters)` | Lightweight count-only query |
| Convenience methods | Named for what they do (`get_by_email`, `add_tag`, `add_note`) |

Filter kwargs passed to `list()` are forwarded directly to Shopify's query params (e.g., `status="open"`, `vendor="Nike"`). Check Shopify API docs for valid filter fields per resource.

---

## 9. Package Exports

`shopify/__init__.py:1-7` re-exports everything callers need. Importing from `shopify` (not `shopify.client`) is the intended usage:

```python
from shopify import ShopifyClient, ShopifyError, Products, Orders, Customers, Webhooks
```

New domain classes must be added to `__init__.py` to follow this convention.
