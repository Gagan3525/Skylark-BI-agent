from typing import List
from app.models.domain import Deal, WorkOrder, DataQualityMetrics, DataQualityReport

def calculate_deals_quality(deals: List[Deal]) -> DataQualityMetrics:
    total = len(deals)
    if total == 0:
        return DataQualityMetrics(notes=["No deals retrieved."])

    usable_value = sum(1 for d in deals if d.value is not None and d.value > 0)
    missing_dates = sum(1 for d in deals if not d.close_date and not d.tentative_close_date)
    missing_prob = sum(1 for d in deals if d.probability is None)
    
    usable_pct = round((usable_value / total) * 100.0, 1)

    notes = [
        f"Total deal records: {total}.",
        f"{usable_value} of {total} ({usable_pct}%) deals have usable numeric deal values.",
        f"{total - usable_value} deals have missing or zero deal values.",
        f"{missing_dates} deals lack close date information.",
        f"{missing_prob} deals lack closure probability."
    ]

    return DataQualityMetrics(
        total_records=total,
        missing_value_count=total - usable_value,
        usable_value_count=usable_value,
        usable_percentage=usable_pct,
        missing_critical_dates_count=missing_dates,
        invalid_dates_count=missing_dates,
        duplicate_identifiers_count=0,
        notes=notes
    )

def calculate_work_orders_quality(work_orders: List[WorkOrder]) -> DataQualityMetrics:
    total = len(work_orders)
    if total == 0:
        return DataQualityMetrics(notes=["No work orders retrieved."])

    usable_amount = sum(1 for wo in work_orders if wo.amount_excl_gst is not None or wo.amount_incl_gst is not None)
    usable_receivable = sum(1 for wo in work_orders if wo.receivable is not None)
    missing_dates = sum(1 for wo in work_orders if not wo.probable_start_date or not wo.probable_end_date)

    usable_pct = round((usable_amount / total) * 100.0, 1)

    notes = [
        f"Total work order records: {total}.",
        f"{usable_amount} of {total} ({usable_pct}%) work orders have usable contract amount figures.",
        f"{usable_receivable} work orders have explicit receivable records.",
        f"{missing_dates} work orders are missing execution start/end target dates."
    ]

    return DataQualityMetrics(
        total_records=total,
        missing_value_count=total - usable_amount,
        usable_value_count=usable_amount,
        usable_percentage=usable_pct,
        missing_critical_dates_count=missing_dates,
        invalid_dates_count=missing_dates,
        duplicate_identifiers_count=0,
        notes=notes
    )

def generate_data_quality_report(deals: List[Deal], work_orders: List[WorkOrder]) -> DataQualityReport:
    dq_deals = calculate_deals_quality(deals)
    dq_wo = calculate_work_orders_quality(work_orders)
    
    caveats = []
    if dq_deals.usable_percentage < 100:
        caveats.append(f"Pipeline totals are based on {dq_deals.usable_value_count} of {dq_deals.total_records} deals due to missing deal values.")
    if dq_wo.missing_critical_dates_count > 0:
        caveats.append(f"{dq_wo.missing_critical_dates_count} work orders have incomplete execution schedule dates.")
    caveats.append("Cross-board matching between Deals and Work Orders is performed on deal names, which may contain ambiguous or non-unique records.")

    return DataQualityReport(
        deals_quality=dq_deals,
        work_orders_quality=dq_wo,
        overall_caveats=caveats
    )
