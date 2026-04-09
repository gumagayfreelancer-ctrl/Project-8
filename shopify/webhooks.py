import hashlib
import hmac
import base64
import os

from .client import ShopifyClient


class Webhooks:
    def __init__(self, client: ShopifyClient):
        self.client = client
        self.api_secret = os.getenv("SHOPIFY_API_SECRET", "")

    def list(self):
        """List all registered webhooks."""
        return self.client.get("webhooks.json")

    def get(self, webhook_id: int):
        """Get a single webhook by ID."""
        return self.client.get(f"webhooks/{webhook_id}.json")

    def count(self):
        """Get total number of registered webhooks."""
        return self.client.get("webhooks/count.json")

    def create(self, topic: str, address: str, format: str = "json"):
        """
        Register a new webhook.
        topic examples:
          "orders/create", "orders/updated", "orders/cancelled"
          "products/create", "products/update", "products/delete"
          "customers/create", "customers/update"
          "inventory_levels/update"
        address: your HTTPS endpoint URL that Shopify will POST to.
        """
        return self.client.post(
            "webhooks.json",
            {"webhook": {"topic": topic, "address": address, "format": format}},
        )

    def update(self, webhook_id: int, address: str):
        """Update the delivery address of an existing webhook."""
        return self.client.put(
            f"webhooks/{webhook_id}.json",
            {"webhook": {"address": address}},
        )

    def delete(self, webhook_id: int):
        """Delete (unregister) a webhook."""
        return self.client.delete(f"webhooks/{webhook_id}.json")

    def verify_signature(self, raw_body: bytes, hmac_header: str) -> bool:
        """
        Verify that an incoming webhook payload was sent by Shopify.
        Call this inside your webhook receiver endpoint BEFORE processing the payload.

        raw_body:    the raw request body as bytes (do NOT decode to str first)
        hmac_header: value of the X-Shopify-Hmac-Sha256 request header

        Returns True if the signature is valid, False otherwise.
        Raises ValueError if SHOPIFY_API_SECRET is not set.
        """
        if not self.api_secret or self.api_secret == "your_api_secret_here":
            raise ValueError(
                "SHOPIFY_API_SECRET is required for webhook verification. "
                "Set it in your .env file."
            )
        digest = hmac.new(
            self.api_secret.encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).digest()
        computed = base64.b64encode(digest).decode("utf-8")
        return hmac.compare_digest(computed, hmac_header)
