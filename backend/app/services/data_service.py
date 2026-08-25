import time
import logging
from typing import List, Tuple, Optional, Dict, Any
from app.config import settings
from app.services.monday_client import MondayClient
from app.models.domain import Deal, WorkOrder, DataQualityReport
from app.normalization.normalizer import normalize_deals, normalize_work_orders
from app.analytics.data_quality import generate_data_quality_report

logger = logging.getLogger("data_service")

class DataService:
    def __init__(self):
        self._deals_cache: Optional[List[Deal]] = None
        self._work_orders_cache: Optional[List[WorkOrder]] = None
        self._data_quality_cache: Optional[DataQualityReport] = None
        self._last_fetch_time: float = 0.0
        self.cache_ttl_seconds = 300  # 5 minutes

    async def get_data(self, force_refresh: bool = False) -> Tuple[List[Deal], List[WorkOrder], DataQualityReport]:
        now = time.time()
        if not force_refresh and self._deals_cache is not None and (now - self._last_fetch_time < self.cache_ttl_seconds):
            return self._deals_cache, self._work_orders_cache, self._data_quality_cache

        if settings.USE_OFFLINE_DATA:
            logger.warning("USE_OFFLINE_DATA is set to True. Loading offline reference dataset...")
            deals, work_orders = self._load_from_excel()
        else:
            if not settings.MONDAY_API_TOKEN:
                raise ValueError("MONDAY_API_TOKEN is missing in environment variables. Live Monday retrieval requires MONDAY_API_TOKEN.")
            deals, work_orders = await self._fetch_from_monday()

        dq_report = generate_data_quality_report(deals, work_orders)

        self._deals_cache = deals
        self._work_orders_cache = work_orders
        self._data_quality_cache = dq_report
        self._last_fetch_time = now

        return deals, work_orders, dq_report

    async def _fetch_from_monday(self) -> Tuple[List[Deal], List[WorkOrder]]:
        client = MondayClient(settings.MONDAY_API_TOKEN)
        
        deals_raw = await client.fetch_board_items(settings.DEALS_BOARD_ID)
        wo_raw = await client.fetch_board_items(settings.WORK_ORDERS_BOARD_ID)

        deals = normalize_deals(deals_raw.get("items", []))
        work_orders = normalize_work_orders(wo_raw.get("items", []))

        return deals, work_orders

    def _load_from_excel(self) -> Tuple[List[Deal], List[WorkOrder]]:
        """Fallback helper strictly for local development/testing when MONDAY_API_TOKEN is absent."""
        import os
        import openpyxl

        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        deals_file = os.path.join(base_dir, "Deal funnel Data.xlsx")
        wo_file = os.path.join(base_dir, "Work_Order_Tracker Data.xlsx")

        raw_deals = []
        if os.path.exists(deals_file):
            wb = openpyxl.load_workbook(deals_file)
            sheet = wb.active
            headers = [str(cell.value or "").strip() for cell in sheet[1]]
            for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
                if not any(row):
                    continue
                col_vals = []
                for idx, h in enumerate(headers):
                    val = row[idx] if idx < len(row) else ""
                    col_vals.append({"title": h, "text": str(val if val is not None else "")})
                raw_deals.append({"id": str(row_idx), "name": str(row[0] or f"Deal {row_idx}"), "column_values": col_vals})

        raw_wo = []
        if os.path.exists(wo_file):
            wb = openpyxl.load_workbook(wo_file)
            sheet = wb.active
            headers = [str(cell.value or "").strip() for cell in sheet[2]]
            for row_idx, row in enumerate(sheet.iter_rows(min_row=3, values_only=True), start=3):
                if not any(row):
                    continue
                col_vals = []
                for idx, h in enumerate(headers):
                    val = row[idx] if idx < len(row) else ""
                    col_vals.append({"title": h, "text": str(val if val is not None else "")})
                raw_wo.append({"id": str(row_idx), "name": str(row[0] or f"WO {row_idx}"), "column_values": col_vals})

        return normalize_deals(raw_deals), normalize_work_orders(raw_wo)

data_service = DataService()
