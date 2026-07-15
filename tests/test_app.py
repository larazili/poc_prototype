# -*- coding: utf-8 -*-
import pytest
from src.pipeline import fetch_disclosure, get_cik_mapping
from src.ai_engine import analyze_disclosure_ai, contains_prohibited
from src.quiz_engine import generate_financial_quiz

def test_cik_mapping():
    """
    CIK 매핑 정보가 정상적으로 반환되는지 테스트합니다.
    """
    mapping = get_cik_mapping()
    assert isinstance(mapping, dict)
    assert "TSLA" in mapping
    assert "AAPL" in mapping

def test_fetch_disclosure_valid():
    """
    유효한 티커(예: TSLA, BA) 입력 시 정상적으로 공시를 로드하는지 확인합니다.
    """
    # 1. TSLA 테스트
    disc_tsla = fetch_disclosure("TSLA")
    assert disc_tsla["company_name"] != ""
    assert "TSLA" in disc_tsla["company_name"] or "Tesla" in disc_tsla["company_name"]
    assert "body" in disc_tsla
    
    # 2. BA 테스트
    disc_ba = fetch_disclosure("BA")
    assert disc_ba["company_name"] != ""
    assert "body" in disc_ba

def test_fetch_disclosure_invalid():
    """
    유효하지 않은 티커 입력 시 예외를 발생시키는지 확인합니다.
    """
    with pytest.raises(ValueError, match="존재하지 않는 티커입니다"):
        fetch_disclosure("INVALIDTICKER12345")

def test_ai_engine_guardrails():
    """
    AI 요약 엔진의 가드레일이 위반 단어를 탐지하고, 결과적으로 금지어가 단 한 개도 잔존하지 않는지 확인합니다.
    """
    # 1. 시뮬레이션 호재성 공시
    res_tsla = analyze_disclosure_ai("TSLA", "Tesla, Inc.", "호재성", "2026-07-14", "revenue $30.1B, net income $2.8B")
    
    # 금지어가 최종 요약 텍스트에 포함되어 있는지 확인
    summary_combined = " ".join(res_tsla["summary"])
    assert len(contains_prohibited(summary_combined)) == 0
    assert len(contains_prohibited(res_tsla["krw_conversion"])) == 0
    
    # 신호등 레이블이 지정된 범위 내에 있는지 확인
    assert res_tsla["signal"] in ["GREEN", "RED", "YELLOW"]
    
    # 2. 시뮬레이션 악재성 공시
    res_ba = analyze_disclosure_ai("BA", "The Boeing Company", "악재성", "2026-07-10", "lawsuit damages exceeding $1.5 billion")
    summary_combined_ba = " ".join(res_ba["summary"])
    assert len(contains_prohibited(summary_combined_ba)) == 0
    assert len(contains_prohibited(res_ba["krw_conversion"])) == 0
    assert res_ba["signal"] in ["GREEN", "RED", "YELLOW"]

def test_quiz_engine_generation():
    """
    퀴즈 엔진이 알맞은 문제 세트와 150자 이내의 일상 비유 해설을 포함하여 조립하는지 확인합니다.
    """
    company = "Tesla, Inc."
    body_text = "total revenues of $30.1 billion, net income of $2.8 billion, gross margin of 19.5%."
    
    quizzes = generate_financial_quiz("TSLA", company, "GREEN", body_text)
    
    # 3개의 퀴즈 문항이 생성되어야 함
    assert len(quizzes) == 3
    
    for quiz in quizzes:
        assert "question" in quiz
        assert len(quiz["options"]) >= 2
        assert quiz["answer"] in [0, 1, 2]
        
        # 해설 길이가 150자 이내여야 함
        assert len(quiz["explanation"]) <= 150
        # 해설에 비유적인 어조 등이 드러나 있는지 확인 (설명 내용 존재 확인)
        assert len(quiz["explanation"]) > 0

def test_real_ticker_dynamic_processing():
    """
    실제 Ticker (AAPL) 공시를 가져와 동적으로 감성 분석, 요약, 수치 변환, 퀴즈 생성을 돌리고
    더미 데이터(TSLA/BA 등)가 섞이지 않는 실데이터 위주의 처리가 정상 작동하는지 검증합니다.
    """
    # 1. 공시 가져오기
    disc = fetch_disclosure("AAPL")
    assert disc["company_name"] != ""
    assert "body" in disc
    
    # 2. AI 동적 요약 분석 실행 (Gemini API 키가 없어도 동적 시뮬레이터 작동)
    res = analyze_disclosure_ai("AAPL", disc["company_name"], disc["form_type"], disc["filing_date"], disc["body"])
    
    # TSLA 등의 고정 텍스트가 들어가 있지 않아야 함 (진짜 AAPL 정보에 의한 동적 생성 확인)
    summary_combined = " ".join(res["summary"])
    assert "테슬라" not in summary_combined
    assert "보잉" not in summary_combined
    
    # 가드레일 위반어가 전혀 없어야 함
    assert len(contains_prohibited(summary_combined)) == 0
    assert len(contains_prohibited(res["krw_conversion"])) == 0
    
    # 3. 동적 퀴즈 조립 작동 확인
    quizzes = generate_financial_quiz("AAPL", disc["company_name"], res["signal"], disc["body"])
    assert len(quizzes) == 3
    for quiz in quizzes:
        assert "Tesla" not in quiz["question"]
        assert "Boeing" not in quiz["question"]
        assert len(quiz["explanation"]) <= 150

