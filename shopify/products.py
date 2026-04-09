from .client import ShopifyClient


class Products:
    def __init__(self, client: ShopifyClient):
        self.client = client

    def list(self, limit: int = 50, **filters):
        """List products. Filters: status, vendor, product_type, ids, etc."""
        params = {"limit": min(limit, 250), **filters}
        return self.client.get("products.json", params=params)

    def get(self, product_id: int):
        """Get a single product by ID."""
        return self.client.get(f"products/{product_id}.json")

    def create(self, product_data: dict):
        """Create a new product. product_data keys: title, body_html, vendor, variants, etc."""
        return self.client.post("products.json", {"product": product_data})

    def update(self, product_id: int, product_data: dict):
        """Update an existing product."""
        return self.client.put(f"products/{product_id}.json", {"product": product_data})

    def count(self, **filters):
        """Count products. Filters: vendor, product_type, status."""
        return self.client.get("products/count.json", params=filters)

    def list_variants(self, product_id: int):
        """List all variants for a product."""
        return self.client.get(f"products/{product_id}/variants.json")

    def get_inventory_levels(self, inventory_item_ids: list, location_id: int = None):
        """
        Get inventory levels for one or more inventory item IDs.
        inventory_item_ids: list of ints (found on variant.inventory_item_id)
        """
        params = {"inventory_item_ids": ",".join(str(i) for i in inventory_item_ids)}
        if location_id:
            params["location_id"] = location_id
        return self.client.get("inventory_levels.json", params=params)

    def adjust_inventory(self, inventory_item_id: int, location_id: int, adjustment: int):
        """
        Adjust inventory by a relative amount (positive or negative).
        adjustment: e.g. 5 adds 5 units, -3 removes 3 units.
        """
        return self.client.post(
            "inventory_levels/adjust.json",
            {
                "location_id": location_id,
                "inventory_item_id": inventory_item_id,
                "available_adjustment": adjustment,
            },
        )

    def set_inventory(self, inventory_item_id: int, location_id: int, quantity: int):
        """Set inventory to an absolute quantity (replaces current value)."""
        return self.client.post(
            "inventory_levels/set.json",
            {
                "location_id": location_id,
                "inventory_item_id": inventory_item_id,
                "available": quantity,
            },
        )
