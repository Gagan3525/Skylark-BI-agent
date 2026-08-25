from typing import List, Dict, Any, Tuple
from app.models.domain import Deal, WorkOrder
from app.normalization.numbers import parse_number, parse_probability
from app.normalization.dates import parse_date
from app.normalization.statuses import (
    normalize_text,
    normalize_deal_status,
    normalize_execution_status,
    normalize_billing_status,
    normalize_collection_status
)

def _extract_col_dict(column_values: List[Dict[str, Any]]) -> Dict[str, str]:
    """Builds a mapping from normalized title -> text value."""
    result = {}
    for col in column_values or []:
        title = str(col.get("title") or (col.get("column") or {}).get("title") or "").strip().lower()
        text = str(col.get("text") or "").strip()
        if not text and col.get("value"):
            val_str = str(col.get("value"))
            import json
            try:
                val_json = json.loads(val_str)
                if isinstance(val_json, dict):
                    text = str(val_json.get("text") or val_json.get("label") or val_json.get("date") or "")
            except Exception:
                text = val_str
        result[title] = text
    return result

def _get_val(col_dict: Dict[str, str], *keywords: str) -> str:
    """Finds the first key in col_dict matching any keyword."""
    for kw in keywords:
        kw_lower = kw.lower()
        # Direct key match
        if kw_lower in col_dict:
            return col_dict[kw_lower]
        # Partial key match
        for k, v in col_dict.items():
            if kw_lower in k:
                return v
    return ""

def normalize_deals(raw_items: List[Dict[str, Any]]) -> List[Deal]:
    deals = []
    for item in raw_items:
        item_id = str(item.get("id") or "")
        name = normalize_text(item.get("name"))
        col_values = item.get("column_values", [])
        cd = _extract_col_dict(col_values)

        deal_name = name or _get_val(cd, "deal name", "deal")
        owner = _get_val(cd, "owner code", "owner", "bd/kam")
        client = _get_val(cd, "client code", "client", "customer")
        raw_status = _get_val(cd, "deal status", "status")
        norm_status = normalize_deal_status(raw_status)
        
        close_date = parse_date(_get_val(cd, "close date (a)", "close date"))
        tentative_close_date = parse_date(_get_val(cd, "tentative close date"))
        created_date = parse_date(item.get("created_at") or _get_val(cd, "created date"))

        prob_raw = _get_val(cd, "closure probability", "probability")
        prob_val, prob_inferred = parse_probability(prob_raw)

        val_raw = _get_val(cd, "masked deal value", "deal value", "value", "amount")
        deal_value = parse_number(val_raw)

        stage = normalize_text(_get_val(cd, "deal stage", "stage")) or "Unknown"
        product = normalize_text(_get_val(cd, "product deal", "product")) or "Unknown"
        sector = normalize_text(_get_val(cd, "sector/service", "sector", "service")) or "Unknown"

        deals.append(Deal(
            id=item_id,
            deal_name=deal_name,
            owner=owner,
            client=client,
            status=raw_status or "Unknown",
            normalized_status=norm_status,
            close_date=close_date,
            tentative_close_date=tentative_close_date,
            probability=prob_val,
            is_probability_inferred=prob_inferred,
            value=deal_value,
            stage=stage,
            product=product,
            sector=sector,
            created_date=created_date,
            raw_data=item
        ))
    return deals

def normalize_work_orders(raw_items: List[Dict[str, Any]]) -> List[WorkOrder]:
    work_orders = []
    for item in raw_items:
        item_id = str(item.get("id") or "")
        name = normalize_text(item.get("name"))
        col_values = item.get("column_values", [])
        cd = _extract_col_dict(col_values)

        deal_name = name or _get_val(cd, "deal name masked", "deal name", "deal")
        customer = _get_val(cd, "customer name code", "customer", "client")
        serial_no = _get_val(cd, "serial #", "serial", "wo #")
        nature_of_work = normalize_text(_get_val(cd, "nature of work"))
        
        raw_exec = _get_val(cd, "execution status", "status")
        norm_exec = normalize_execution_status(raw_exec)

        data_delivery_date = parse_date(_get_val(cd, "data delivery date"))
        po_loi_date = parse_date(_get_val(cd, "date of po/loi", "po date"))
        document_type = normalize_text(_get_val(cd, "document type"))
        probable_start_date = parse_date(_get_val(cd, "probable start date"))
        probable_end_date = parse_date(_get_val(cd, "probable end date"))

        owner = _get_val(cd, "bd/kam personnel code", "bd/kam", "owner")
        sector = normalize_text(_get_val(cd, "sector")) or "Unknown"
        type_of_work = normalize_text(_get_val(cd, "type of work"))
        software_platform = normalize_text(_get_val(cd, "is any skylark software platform", "software"))

        last_invoice_date = parse_date(_get_val(cd, "last invoice date"))
        latest_invoice_no = normalize_text(_get_val(cd, "latest invoice no."))

        amount_excl_gst = parse_number(_get_val(cd, "amount in rupees (excl of gst)", "excl of gst"))
        amount_incl_gst = parse_number(_get_val(cd, "amount in rupees (incl of gst)", "incl of gst"))
        billed_excl = parse_number(_get_val(cd, "billed value in rupees (excl of gst.)", "billed value excl"))
        billed_incl = parse_number(_get_val(cd, "billed value in rupees (incl of gst.)", "billed value incl"))
        collected = parse_number(_get_val(cd, "collected amount in rupees", "collected amount"))
        to_be_billed_excl = parse_number(_get_val(cd, "amount to be billed in rs. (exl. of gst)", "to be billed excl"))
        to_be_billed_incl = parse_number(_get_val(cd, "amount to be billed in rs. (incl. of gst)", "to be billed incl"))
        receivable = parse_number(_get_val(cd, "amount receivable", "receivable"))
        ar_priority = normalize_text(_get_val(cd, "ar priority account"))

        inv_status = normalize_text(_get_val(cd, "invoice status"))
        bill_status = _get_val(cd, "billing status")
        norm_bill_status = normalize_billing_status(bill_status)

        coll_status = _get_val(cd, "collection status")
        norm_coll_status = normalize_collection_status(coll_status)
        collection_date = parse_date(_get_val(cd, "collection date"))

        work_orders.append(WorkOrder(
            id=item_id,
            deal_name=deal_name,
            customer=customer,
            serial_no=serial_no,
            nature_of_work=nature_of_work,
            execution_status=raw_exec or "Unknown",
            normalized_execution_status=norm_exec,
            data_delivery_date=data_delivery_date,
            po_loi_date=po_loi_date,
            document_type=document_type,
            probable_start_date=probable_start_date,
            probable_end_date=probable_end_date,
            owner=owner,
            sector=sector,
            type_of_work=type_of_work,
            software_platform=software_platform,
            last_invoice_date=last_invoice_date,
            latest_invoice_no=latest_invoice_no,
            amount_excl_gst=amount_excl_gst,
            amount_incl_gst=amount_incl_gst,
            billed_value_excl_gst=billed_excl,
            billed_value_incl_gst=billed_incl,
            collected_amount=collected,
            to_be_billed_excl_gst=to_be_billed_excl,
            to_be_billed_incl_gst=to_be_billed_incl,
            receivable=receivable,
            ar_priority=ar_priority,
            invoice_status=inv_status,
            billing_status=bill_status or "Unknown",
            normalized_billing_status=norm_bill_status,
            collection_status=coll_status or "Unknown",
            normalized_collection_status=norm_coll_status,
            collection_date=collection_date,
            raw_data=item
        ))
    return work_orders
