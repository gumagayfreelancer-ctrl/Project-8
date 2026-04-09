from .client import ShopifyClient


class Customers:
    def __init__(self, client: ShopifyClient):
        self.client = client

    def list(self, limit: int = 50, **filters):
        """
        List customers. Filters: created_at_min, updated_at_min, ids, etc.
        """
        params = {"limit": min(limit, 250), **filters}
        return self.client.get("customers.json", params=params)

    def get(self, customer_id: int):
        """Get a single customer by ID."""
        return self.client.get(f"customers/{customer_id}.json")

    def count(self):
        """Get total customer count."""
        return self.client.get("customers/count.json")

    def search(self, query: str, limit: int = 10):
        """
        Search customers by name, email, phone, etc.
        Examples:
          search("email:someone@example.com")
          search("John Smith")
          search("country:US")
        """
        params = {"query": query, "limit": min(limit, 250)}
        return self.client.get("customers/search.json", params=params)

    def get_by_email(self, email: str):
        """Convenience method to look up a customer by exact email."""
        result = self.search(f"email:{email}", limit=1)
        customers = result.get("customers", [])
        return customers[0] if customers else None

    def get_orders(self, customer_id: int, status: str = "any"):
        """Get all orders placed by a customer."""
        return self.client.get(
            f"customers/{customer_id}/orders.json",
            params={"status": status},
        )

    def update(self, customer_id: int, customer_data: dict):
        """
        Update a customer. Editable fields: first_name, last_name, email,
        phone, note, tags, accepts_marketing.
        """
        return self.client.put(
            f"customers/{customer_id}.json",
            {"customer": customer_data},
        )

    def add_tag(self, customer_id: int, tag: str):
        """Convenience method to append a tag to a customer."""
        customer = self.get(customer_id)["customer"]
        existing_tags = customer.get("tags", "")
        tags = [t.strip() for t in existing_tags.split(",") if t.strip()]
        if tag not in tags:
            tags.append(tag)
        return self.update(customer_id, {"tags": ", ".join(tags)})
