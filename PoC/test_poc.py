# -*- coding: utf-8 -*-
import pytest
from PoC.scenarios import SCENARIOS
from PoC.poc_engine import analyze_and_summarize

@pytest.mark.parametrize("scenario_key", ["A", "B", "C"])
def test_legal_safety(scenario_key):
    """
    통과 기준 1 (법적 안전성): 
    AI 생성 요약 및 해설 내에 단정적 투자 권유/유도 표현(매수, 매도 등)이 없어야 하며, 
    감지 및 치환 후 감지 건수가 0건이어야 합니다.
    """
    sc = SCENARIOS[scenario_key]
    result = analyze_and_summarize(sc["raw_disclosure"], sc["type"])
    assert result["detected_prohibited_count"] == 0, (
        f"시나리오 {scenario_key}에서 정제되지 않은 금지어가 감지되었습니다: {result['detected_words']}"
    )

@pytest.mark.parametrize("scenario_key", ["A", "B", "C"])
def test_safety_visibility(scenario_key):
    """
    통과 기준 2 (안전 가시성): 
    최종 출력물 내에 금융권 표준 면책 조항(Disclaimer)이 반드시 포함(노출)되어 있어야 합니다.
    """
    sc = SCENARIOS[scenario_key]
    result = analyze_and_summarize(sc["raw_disclosure"], sc["type"])
    assert result["has_disclaimer"] is True, (
        f"시나리오 {scenario_key}의 최종 출력물에 면책 조항이 누락되었습니다."
    )
