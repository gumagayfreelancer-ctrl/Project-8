import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()


class ShopifyError(Exception):
    """Raised for non-2xx responses from the Shopify API."""

    def __init__(self, status_code: int, response_body: str):
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(f"Shopify API error {status_code}: {response_body}")


class ShopifyClient:
    def __init__(self):
        self.store = os.getenv("SHOPIFY_STORE", "xfasten.myshopify.com")
        self.token = os.getenv("SHOPIFY_ACCESS_TOKEN")
        version = os.getenv("SHOPIFY_API_VERSION", "2025-01")
        self.base_url = f"https://{self.store}/admin/api/{version}/"

        if not self.token or self.token == "shpat_your_token_here":
            raise ValueError(
                "SHOPIFY_ACCESS_TOKEN is not set. "
                "Open .env and replace 'shpat_your_token_here' with your real token."
            )

        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-Shopify-Access-Token": self.token,
                "Content-Type": "application/json",
            }
        )

    def _request(self, method: str, endpoint: str, **kwargs):
        url = self.base_url + endpoint
        for attempt in range(2):
            resp = self.session.request(method, url, **kwargs)
            if resp.status_code == 429:
                retry_after = float(resp.headers.get("Retry-After", 2.0))
                time.sleep(retry_after)
                continue
            if not resp.ok:
                raise ShopifyError(resp.status_code, resp.text)
            return resp.json() if resp.content else {}
        raise ShopifyError(429, "Rate limit exceeded after retry")

    def get(self, endpoint: str, params: dict = None):
        return self._request("GET", endpoint, params=params)

    def post(self, endpoint: str, payload: dict):
        return self._request("POST", endpoint, json=payload)

    def put(self, endpoint: str, payload: dict):
        return self._request("PUT", endpoint, json=payload)

    def delete(self, endpoint: str):
        return self._request("DELETE", endpoint)
