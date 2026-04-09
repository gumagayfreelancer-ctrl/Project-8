from shopify import ShopifyClient, ShopifyError, Products, Orders, Customers, Webhooks


def main():
    try:
        client = ShopifyClient()
    except ValueError as e:
        print(f"Configuration error: {e}")
        return

    products  = Products(client)
    orders    = Orders(client)
    customers = Customers(client)
    webhooks  = Webhooks(client)

    print("=" * 50)
    print("Shopify API connection test — xfasten.myshopify.com")
    print("=" * 50)

    # --- Products ---
    try:
        result = products.list(limit=5, status="active")
        items = result.get("products", [])
        print(f"\nProducts ({len(items)} returned):")
        for p in items:
            print(f"  [{p['id']}] {p['title']} — {len(p.get('variants', []))} variant(s)")
    except ShopifyError as e:
        print(f"\nProducts error: {e}")

    # --- Orders ---
    try:
        result = orders.list(status="open", limit=5)
        items = result.get("orders", [])
        count = orders.count(status="open").get("count", "?")
        print(f"\nOpen orders ({count} total, showing {len(items)}):")
        for o in items:
            print(f"  [{o['id']}] {o['name']} — {o['financial_status']} — {o['total_price']} {o['currency']}")
    except ShopifyError as e:
        print(f"\nOrders error: {e}")

    # --- Customers ---
    try:
        result = customers.list(limit=5)
        items = result.get("customers", [])
        count = customers.count().get("count", "?")
        print(f"\nCustomers ({count} total, showing {len(items)}):")
        for c in items:
            print(f"  [{c['id']}] {c.get('first_name', '')} {c.get('last_name', '')} — {c.get('email', '')}")
    except ShopifyError as e:
        print(f"\nCustomers error: {e}")

    # --- Webhooks ---
    try:
        result = webhooks.list()
        items = result.get("webhooks", [])
        print(f"\nRegistered webhooks ({len(items)}):")
        if items:
            for w in items:
                print(f"  [{w['id']}] {w['topic']} → {w['address']}")
        else:
            print("  No webhooks registered yet.")
    except ShopifyError as e:
        print(f"\nWebhooks error: {e}")

    print("\n" + "=" * 50)
    print("Done.")


if __name__ == "__main__":
    main()
