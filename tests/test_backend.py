import pytest
from datetime import datetime
from app.normalization.numbers import parse_number, parse_probability
from app.normalization.dates import parse_date, get_quarter
from app.normalization.statuses import normalize_deal_status, normalize_execution_status
from app.models.domain import Deal, WorkOrder
from app.analytics.metrics import get_pipeline_metrics, get_operations_metrics
from app.analytics.data_quality import generate_data_quality_report

def test_numeric_normalization():
    assert parse_number("$1,20,000") == 120000.0
    assert parse_number("₹120,000.50") == 120000.50
    assert parse_number("120000") == 120000.0
    assert parse_number("N/A") is None
    assert parse_number("-") is None
    assert parse_number(None) is None

def test_probability_parsing():
    assert parse_probability("High") == (80.0, True)
    assert parse_probability("Medium") == (50.0, True)
    assert parse_probability("Low") == (20.0, True)
    assert parse_probability("50%") == (50.0, False)
    assert parse_probability("0.75") == (75.0, False)

def test_date_parsing():
    d1 = parse_date("2025-09-27")
    assert d1 is not None and d1.year == 2025 and d1.month == 9 and d1.day == 27
    assert get_quarter(d1) == "2025-Q3"
    
    d2 = parse_date("15/06/2025")
    assert d2 is not None and d2.year == 2025 and d2.month == 6 and d2.day == 15
    assert get_quarter(d2) == "2025-Q2"

def test_status_normalization():
    assert normalize_deal_status("Closed Won") == "Won"
    assert normalize_deal_status("In Negotiation") == "Open"
    assert normalize_deal_status("Closed Lost") == "Lost"
    assert normalize_execution_status("Data Delivered") == "Completed"

def test_pipeline_metrics():
    deals = [
        Deal(id="1", deal_name="Deal 1", status="Open", normalized_status="Open", value=100000.0, probability=80.0, sector="Energy"),
        Deal(id="2", deal_name="Deal 2", status="Open", normalized_status="Open", value=200000.0, probability=50.0, sector="Energy"),
        Deal(id="3", deal_name="Deal 3", status="Won", normalized_status="Won", value=150000.0, probability=100.0, sector="Mining"),
    ]
    res = get_pipeline_metrics(deals, sector_filter="Energy")
    assert res["total_deals_count"] == 2
    assert res["open_deals_count"] == 2
    assert res["total_pipeline_value"] == 300000.0
    assert res["weighted_pipeline_value"] == 180000.0  # 100k*0.8 + 200k*0.5

def test_operations_metrics():
    wos = [
        WorkOrder(id="1", deal_name="Deal 1", customer="Cust A", amount_excl_gst=100000.0, billed_value_excl_gst=100000.0, collected_amount=60000.0, receivable=40000.0, sector="Energy"),
        WorkOrder(id="2", deal_name="Deal 2", customer="Cust B", amount_excl_gst=200000.0, billed_value_excl_gst=0.0, collected_amount=0.0, receivable=0.0, sector="Mining"),
    ]
    res = get_operations_metrics(wos)
    assert res["total_work_orders_count"] == 2
    assert res["total_receivables"] == 40000.0
    assert len(res["top_receivables"]) == 1

def test_data_quality_report():
    deals = [
        Deal(id="1", deal_name="D1", value=100.0),
        Deal(id="2", deal_name="D2", value=None)
    ]
    wos = [
        WorkOrder(id="1", deal_name="W1", amount_excl_gst=200.0)
    ]
    report = generate_data_quality_report(deals, wos)
    assert report.deals_quality.usable_value_count == 1
    assert report.deals_quality.total_records == 2
    assert report.deals_quality.usable_percentage == 50.0

def test_monday_column_id_mapping():
    from app.normalization.normalizer import normalize_deals
    raw_board_items = [
        {
            "id": "101",
            "name": "Scooby Deal",
            "column_values": [
                {"id": "status_col", "text": "Won", "value": None},
                {"id": "numbers_col", "text": "150000", "value": None},
                {"id": "text_col", "text": "Energy", "value": None}
            ]
        }
    ]
    # Set titles based on column id mapping
    col_map = {"status_col": "Deal Status", "numbers_col": "Masked Deal value", "text_col": "Sector/service"}
    for item in raw_board_items:
        for cv in item["column_values"]:
            cv["title"] = col_map.get(cv["id"], "")

    deals = normalize_deals(raw_board_items)
    assert len(deals) == 1
    assert deals[0].deal_name == "Scooby Deal"
    assert deals[0].normalized_status == "Won"
    assert deals[0].value == 150000.0
    assert deals[0].sector == "Energy"
