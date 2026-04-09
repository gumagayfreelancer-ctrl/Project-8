from .client import ShopifyClient


class Orders:
    def __init__(self, client: ShopifyClient):
        self.client = client

    def list(self, status: str = "open", limit: int = 50, **filters):
        """
        List orders. status: open, closed, cancelled, any.
        Filters: financial_status, fulfillment_status, created_at_min, etc.
        """
        params = {"status": status, "limit": min(limit, 250), **filters}
        return self.client.get("orders.json", params=params)

    def get(self, order_id: int):
        """Get a single order by ID."""
        return self.client.get(f"orders/{order_id}.json")

    def count(self, status: str = "open", **filters):
        """Count orders by status."""
        params = {"status": status, **filters}
        return self.client.get("orders/count.json", params=params)

    def update(self, order_id: int, order_data: dict):
        """
        Update an order. Editable fields: note, tags, email, shipping_address.
        Example: update(123, {"tags": "vip, priority"})
        """
        return self.client.put(f"orders/{order_id}.json", {"order": order_data})

    def cancel(self, order_id: int, reason: str = "other", notify_customer: bool = False):
        """
        Cancel an order. reason: customer, inventory, fraud, declined, other.
        """
        return self.client.post(
            f"orders/{order_id}/cancel.json",
            {"reason": reason, "email": notify_customer},
        )

    def close(self, order_id: int):
        """Mark an order as closed (archived)."""
        return self.client.post(f"orders/{order_id}/close.json", {})

    def fulfill(
        self,
        order_id: int,
        location_id: int,
        tracking_number: str = None,
        tracking_company: str = None,
        notify_customer: bool = True,
    ):
        """
        Fulfill all line items in an order from a given location.
        tracking_company examples: "UPS", "FedEx", "USPS".
        """
        fulfillment = {
            "location_id": location_id,
            "notify_customer": notify_customer,
        }
        if tracking_number:
            fulfillment["tracking_number"] = tracking_number
        if tracking_company:
            fulfillment["tracking_company"] = tracking_company
        return self.client.post(
            f"orders/{order_id}/fulfillments.json",
            {"fulfillment": fulfillment},
        )

    def list_fulfillments(self, order_id: int):
        """List all fulfillments for an order."""
        return self.client.get(f"orders/{order_id}/fulfillments.json")

    def add_note(self, order_id: int, note: str):
        """Convenience method to update just the order note."""
        return self.update(order_id, {"note": note})
