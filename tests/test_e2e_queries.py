import pytest
import asyncio
from app.agent.orchestrator import orchestrator

@pytest.mark.asyncio
async def test_query_1_energy_pipeline():
    res = await orchestrator.process_query("How's our pipeline looking for the energy sector this quarter?")
    assert "answer" in res
    assert res["metrics"]["detected_filters"]["sector"] == "Energy"
    assert res["answer"] is not None
    assert len(res["sources"]) > 0

@pytest.mark.asyncio
async def test_query_2_strongest_pipeline_sectors():
    res = await orchestrator.process_query("Which sectors have the strongest sales pipeline?")
    assert "answer" in res
    assert "pipeline_by_sector" in res["metrics"]["pipeline_metrics"]
    assert res["answer"] is not None

@pytest.mark.asyncio
async def test_query_3_deals_stuck():
    res = await orchestrator.process_query("Where are deals getting stuck in the funnel?")
    assert "answer" in res
    assert "pipeline_by_stage" in res["metrics"]["pipeline_metrics"]
    assert res["answer"] is not None

@pytest.mark.asyncio
async def test_query_4_billed_vs_collected():
    res = await orchestrator.process_query("How much have we billed versus collected?")
    assert "answer" in res
    assert "total_billed_value" in res["metrics"]["operations_metrics"]
    assert "total_collected_amount" in res["metrics"]["operations_metrics"]

@pytest.mark.asyncio
async def test_query_5_high_value_deals_ops_issues():
    res = await orchestrator.process_query("Which accounts have high-value deals but operational issues?")
    assert "answer" in res
    assert "cross_board_metrics" in res["metrics"]

@pytest.mark.asyncio
async def test_query_6_receivables():
    res = await orchestrator.process_query("What are our biggest receivables?")
    assert "answer" in res
    assert "total_receivables" in res["metrics"]["operations_metrics"]

@pytest.mark.asyncio
async def test_query_7_leadership_update():
    res = await orchestrator.process_query("Give me a leadership update.")
    assert "answer" in res
    assert "data_quality" in res

@pytest.mark.asyncio
async def test_query_8_clarification():
    res = await orchestrator.process_query("Show me the pipeline")
    assert res.get("clarification_needed") is not None

@pytest.mark.asyncio
async def test_query_9_hallucination_prevention():
    res = await orchestrator.process_query("What was our exact EBITDA margin?")
    assert "EBITDA" in res["answer"] or "out-of-scope" in res["answer"].lower()
