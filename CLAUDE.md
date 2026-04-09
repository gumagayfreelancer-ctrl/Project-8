# CLAUDE.md

## Project Overview

Shopify Admin REST API client for **xfasten.myshopify.com**. Provides Python domain classes for managing products/inventory, orders, customers, and webhooks. Not a web app — this is a library/script layer for direct store automation.

## Tech Stack

- **Python 3.7+** (f-strings, type hints)
- **requests 2.32.3** — HTTP transport
- **python-dotenv 1.0.1** — credential loading from `.env`
- **Shopify Admin REST API 2025-01**

## Key Directories and Files

```
shopify/          Core package
  client.py       HTTP session, auth, rate-limit retry, ShopifyError
  products.py     Products and inventory domain
  orders.py       Orders, fulfillment, cancellation
  customers.py    Customer data and search
  webhooks.py     Webhook CRUD and HMAC signature verification
  __init__.py     Public exports

main.py           Entry point — instantiates all domain classes and demos each
.env              Credentials (never commit) — copy from .env.example
.env.example      Credential template
requirements.txt  Two dependencies: requests, python-dotenv
```

## Environment Variables

All read in `shopify/client.py:19-28`. Required:

| Variable | Required | Default |
|---|---|---|
| `SHOPIFY_ACCESS_TOKEN` | Yes | — |
| `SHOPIFY_STORE` | No | `xfasten.myshopify.com` |
| `SHOPIFY_API_VERSION` | No | `2025-01` |
| `SHOPIFY_API_KEY` | For webhook HMAC only | — |
| `SHOPIFY_API_SECRET` | For webhook HMAC only | — |

## Essential Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the demo (tests live connection to all four domains)
python main.py

# Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # macOS/Linux
```

There are no automated tests yet. Manual verification: run `main.py` and confirm output shows products, open orders, and customer counts matching the Shopify Admin dashboard.

## Adding a New Domain

1. Create `shopify/<domain>.py` — constructor takes `ShopifyClient`, methods call `self.client.get/post/put/delete`
2. Export the class in `shopify/__init__.py:1-7`
3. Instantiate in `main.py` and add a try-except demo block

See `.claude/docs/architectural_patterns.md` for the full pattern.

## Additional Documentation

- [`.claude/docs/architectural_patterns.md`](.claude/docs/architectural_patterns.md) — Dependency injection, HTTP layer design, error handling, payload conventions, rate limiting. **Check this before adding any new domain class or modifying the client.**
