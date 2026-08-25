from datetime import datetime
from typing import List, Dict, Any, Optional
from app.models.domain import Deal, WorkOrder
from app.normalization.dates import get_quarter

def get_pipeline_metrics(deals: List[Deal], sector_filter: Optional[str] = None, quarter_filter: Optional[str] = None) -> Dict[str, Any]:
    filtered_deals = deals

    if sector_filter:
        sec_clean = sector_filter.lower().strip()
        filtered_deals = [d for d in filtered_deals if sec_clean in d.sector.lower()]

    if quarter_filter:
        q_clean = quarter_filter.upper().strip()
        filtered_deals = [
            d for d in filtered_deals 
            if (d.close_date and get_quarter(d.close_date) == q_clean) or 
               (d.tentative_close_date and get_quarter(d.tentative_close_date) == q_clean)
        ]

    total_deals = len(filtered_deals)
    open_deals = [d for d in filtered_deals if d.normalized_status == "Open"]
    won_deals = [d for d in filtered_deals if d.normalized_status == "Won"]
    lost_deals = [d for d in filtered_deals if d.normalized_status == "Lost"]

    open_deals_with_value = [d for d in open_deals if d.value is not None]
    total_pipeline_val = sum(d.value for d in open_deals_with_value)
    
    weighted_pipeline_val = 0.0
    for d in open_deals:
        if d.value is not None:
            prob = d.probability if d.probability is not None else 50.0 # fallback default 50%
            weighted_pipeline_val += d.value * (prob / 100.0)

    avg_deal_val = (total_pipeline_val / len(open_deals_with_value)) if open_deals_with_value else 0.0

    # Sector breakdown
    by_sector: Dict[str, Dict[str, Any]] = {}
    for d in open_deals:
        sec = d.sector or "Unknown"
        if sec not in by_sector:
            by_sector[sec] = {"count": 0, "total_value": 0.0, "weighted_value": 0.0}
        by_sector[sec]["count"] += 1
        if d.value is not None:
            by_sector[sec]["total_value"] += d.value
            prob = d.probability if d.probability is not None else 50.0
            by_sector[sec]["weighted_value"] += d.value * (prob / 100.0)

    # Stage breakdown
    by_stage: Dict[str, Dict[str, Any]] = {}
    for d in open_deals:
        stg = d.stage or "Unknown"
        if stg not in by_stage:
            by_stage[stg] = {"count": 0, "total_value": 0.0}
        by_stage[stg]["count"] += 1
        if d.value is not None:
            by_stage[stg]["total_value"] += d.value

    # Owner breakdown
    by_owner: Dict[str, Dict[str, Any]] = {}
    for d in open_deals:
        own = d.owner or "Unknown"
        if own not in by_owner:
            by_owner[own] = {"count": 0, "total_value": 0.0}
        by_owner[own]["count"] += 1
        if d.value is not None:
            by_owner[own]["total_value"] += d.value

    # Product breakdown
    by_product: Dict[str, Dict[str, Any]] = {}
    for d in open_deals:
        prod = d.product or "Unknown"
        if prod not in by_product:
            by_product[prod] = {"count": 0, "total_value": 0.0}
        by_product[prod]["count"] += 1
        if d.value is not None:
            by_product[prod]["total_value"] += d.value

    win_rate = (len(won_deals) / (len(won_deals) + len(lost_deals)) * 100.0) if (len(won_deals) + len(lost_deals)) > 0 else 0.0

    return {
        "sector_filter": sector_filter,
        "quarter_filter": quarter_filter,
        "total_deals_count": total_deals,
        "open_deals_count": len(open_deals),
        "won_deals_count": len(won_deals),
        "lost_deals_count": len(lost_deals),
        "open_deals_usable_value_count": len(open_deals_with_value),
        "total_pipeline_value": round(total_pipeline_val, 2),
        "weighted_pipeline_value": round(weighted_pipeline_val, 2),
        "average_deal_value": round(avg_deal_val, 2),
        "win_rate_percentage": round(win_rate, 1),
        "pipeline_by_sector": by_sector,
        "pipeline_by_stage": by_stage,
        "pipeline_by_owner": by_owner,
        "pipeline_by_product": by_product,
    }

def get_operations_metrics(work_orders: List[WorkOrder], sector_filter: Optional[str] = None) -> Dict[str, Any]:
    filtered = work_orders
    if sector_filter:
        sec_clean = sector_filter.lower().strip()
        filtered = [wo for wo in filtered if sec_clean in wo.sector.lower()]

    total_wo = len(filtered)
    
    by_exec_status: Dict[str, int] = {}
    by_sector: Dict[str, int] = {}
    by_billing_status: Dict[str, int] = {}
    by_collection_status: Dict[str, int] = {}

    total_order_val = 0.0
    total_billed_val = 0.0
    total_collected_val = 0.0
    total_receivable_val = 0.0

    receivables_list = []
    at_risk_work_orders = []
    now = datetime.now()

    for wo in filtered:
        # Execution status count
        ex_st = wo.normalized_execution_status or "Unknown"
        by_exec_status[ex_st] = by_exec_status.get(ex_st, 0) + 1

        # Sector count
        sec = wo.sector or "Unknown"
        by_sector[sec] = by_sector.get(sec, 0) + 1

        # Billing status count
        b_st = wo.normalized_billing_status or "Unknown"
        by_billing_status[b_st] = by_billing_status.get(b_st, 0) + 1

        # Collection status count
        c_st = wo.normalized_collection_status or "Unknown"
        by_collection_status[c_st] = by_collection_status.get(c_st, 0) + 1

        if wo.amount_excl_gst is not None:
            total_order_val += wo.amount_excl_gst
        elif wo.amount_incl_gst is not None:
            total_order_val += wo.amount_incl_gst

        if wo.billed_value_excl_gst is not None:
            total_billed_val += wo.billed_value_excl_gst
        elif wo.billed_value_incl_gst is not None:
            total_billed_val += wo.billed_value_incl_gst

        if wo.collected_amount is not None:
            total_collected_val += wo.collected_amount

        rec = wo.receivable
        if rec is None and wo.billed_value_excl_gst and wo.collected_amount is not None:
            rec = max(0.0, wo.billed_value_excl_gst - wo.collected_amount)

        if rec and rec > 0:
            total_receivable_val += rec
            receivables_list.append({
                "deal_name": wo.deal_name,
                "customer": wo.customer,
                "receivable_amount": rec,
                "priority": wo.ar_priority,
                "billing_status": wo.billing_status,
                "collection_status": wo.collection_status
            })

        # Identify risks
        risk_reasons = []
        if wo.probable_end_date and wo.probable_end_date < now and wo.normalized_execution_status != "Completed":
            risk_reasons.append(f"Overdue execution (Target end date was {wo.probable_end_date.strftime('%Y-%m-%d')})")
        if wo.normalized_collection_status in ("Overdue", "Uncollected") and rec and rec > 50000:
            risk_reasons.append(f"High overdue receivable (₹{rec:,.2f})")
        if wo.normalized_execution_status == "Completed" and wo.normalized_billing_status in ("Unbilled", "Update Required"):
            risk_reasons.append("Execution completed but invoice not billed / update required")

        if risk_reasons:
            at_risk_work_orders.append({
                "deal_name": wo.deal_name,
                "customer": wo.customer,
                "execution_status": wo.execution_status,
                "sector": wo.sector,
                "reasons": risk_reasons
            })

    # Sort receivables by amount descending
    receivables_list.sort(key=lambda x: x["receivable_amount"], reverse=True)

    return {
        "sector_filter": sector_filter,
        "total_work_orders_count": total_wo,
        "execution_status_counts": by_exec_status,
        "sector_counts": by_sector,
        "billing_status_counts": by_billing_status,
        "collection_status_counts": by_collection_status,
        "total_order_value": round(total_order_val, 2),
        "total_billed_value": round(total_billed_val, 2),
        "total_collected_amount": round(total_collected_val, 2),
        "total_receivables": round(total_receivable_val, 2),
        "top_receivables": receivables_list[:10],
        "at_risk_work_orders": at_risk_work_orders[:10],
        "at_risk_count": len(at_risk_work_orders)
    }

def get_cross_board_metrics(deals: List[Deal], work_orders: List[WorkOrder]) -> Dict[str, Any]:
    """Links Deals and Work Orders based on deal name."""
    wo_by_deal: Dict[str, List[WorkOrder]] = {}
    for wo in work_orders:
        d_name = wo.deal_name.lower().strip()
        if d_name:
            if d_name not in wo_by_deal:
                wo_by_deal[d_name] = []
            wo_by_deal[d_name].append(wo)

    won_deals_without_wo = []
    high_value_deals_with_risk = []

    for d in deals:
        d_name_clean = d.deal_name.lower().strip()
        matching_wos = wo_by_deal.get(d_name_clean, [])

        if d.normalized_status == "Won" and not matching_wos:
            won_deals_without_wo.append({
                "deal_name": d.deal_name,
                "client": d.client,
                "value": d.value,
                "sector": d.sector
            })

        if d.value and d.value > 100000:
            for wo in matching_wos:
                if wo.normalized_execution_status in ("Not Started", "On Hold") or wo.normalized_collection_status == "Overdue":
                    high_value_deals_with_risk.append({
                        "deal_name": d.deal_name,
                        "deal_value": d.value,
                        "execution_status": wo.execution_status,
                        "collection_status": wo.collection_status,
                        "customer": wo.customer
                    })

    return {
        "matched_deals_count": sum(1 for d in deals if d.deal_name.lower().strip() in wo_by_deal),
        "won_deals_without_ops_record": won_deals_without_wo[:10],
        "high_value_commercial_deals_with_ops_risk": high_value_deals_with_risk[:10]
    }
