import httpx
import logging
from typing import Dict, List, Any, Optional

from app.config import settings

logger = logging.getLogger("monday_client")
logger.setLevel(logging.INFO)

class MondayClient:
    def __init__(self, api_token: str, api_url: Optional[str] = None):
        self.api_token = api_token
        self.api_url = api_url or settings.MONDAY_API_URL
        self.headers = {
            "Authorization": api_token,
            "Content-Type": "application/json",
            "API-Version": "2023-10"
        }

    async def _execute_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.api_token:
            raise ValueError("MONDAY_API_TOKEN is not set.")
            
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                self.api_url,
                json={"query": query, "variables": variables or {}},
                headers=self.headers
            )
            if response.status_code != 200:
                raise Exception(f"Monday API returned HTTP {response.status_code}: {response.text}")
            
            data = response.json()
            if "errors" in data and data["errors"]:
                raise Exception(f"Monday API GraphQL error: {data['errors']}")
            return data.get("data", {})

    async def fetch_board_items(self, board_id: str) -> Dict[str, Any]:
        """
        Fetches all items from a Monday board using pagination.
        Returns dict containing board columns and list of items.
        """
        # Initial query for columns and first page of items
        query_initial = """
        query ($board_id: [ID!]) {
          boards (ids: $board_id) {
            id
            name
            columns {
              id
              title
              type
            }
            items_page (limit: 100) {
              cursor
              items {
                id
                name
                created_at
                column_values {
                  id
                  text
                  value
                }
              }
            }
          }
        }
        """

        data = await self._execute_query(query_initial, {"board_id": [board_id]})
        boards = data.get("boards", [])
        if not boards:
            raise Exception(f"Board ID {board_id} not found or inaccessible.")

        board = boards[0]
        columns = board.get("columns", [])
        items_page = board.get("items_page", {})
        items = list(items_page.get("items", []))
        cursor = items_page.get("cursor")

        # Query subsequent pages using next_items_page cursor
        query_next = """
        query ($cursor: String!) {
          next_items_page (limit: 100, cursor: $cursor) {
            cursor
            items {
              id
              name
              created_at
              column_values {
                id
                text
                value
              }
            }
          }
        }
        """

        while cursor:
            next_data = await self._execute_query(query_next, {"cursor": cursor})
            next_page = next_data.get("next_items_page", {})
            next_items = next_page.get("items", [])
            items.extend(next_items)
            cursor = next_page.get("cursor")

        # Map column_values.id to columns.id to set column title
        col_id_to_title = {c.get("id"): c.get("title") for c in columns if c.get("id") and c.get("title")}
        for it in items:
            for cv in it.get("column_values", []):
                cv["title"] = col_id_to_title.get(cv.get("id"), "")

        return {
            "board_id": board_id,
            "board_name": board.get("name"),
            "columns": columns,
            "items": items
        }
