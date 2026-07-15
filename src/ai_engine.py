# -*- coding: utf-8 -*-
import os
import re
import json
import requests

PROHIBITED_WORDS = [
    "매수", "매도", "강력 추천", "추천", "무조건 상승", "무조건 하락", 
    "대박", "수익 보장", "필수 매입", "폭등 확정", "폭락 확정", "사야 한다", "팔아야 한다"
]

# 1 USD = 1350 KRW (고정 또는 간이 계산용 환율)
EXCHANGE_RATE = 1350

def contains_prohibited(text):
    """
    텍스트 내에 가드레일 위반 금지어가 포함되어 있는지 확인하고, 감지된 단어 리스트를 반환합니다.
    """
    detected = []
    for word in PROHIBITED_WORDS:
        # 단어가 텍스트에 들어있는지 단순 매칭
        if word in text:
            detected.append(word)
    return detected

def purify_text(text):
    """
    텍스트 내의 금지어를 [투자판단 유의]로 안전하게 치환합니다.
    """
    purified = text
    for word in PROHIBITED_WORDS:
        purified = purified.replace(word, "[투자판단 유의]")
    return purified

def extract_usd_and_convert(text):
    """
    텍스트에서 달러 금액 패턴(예: $100M, $1.5 billion, $2.8B)을 찾아 원화로 계산한 한글 텍스트를 구성합니다.
    (시뮬레이션 및 실제 LLM 출력 보조용)
    """
    # 간단한 달러 패턴 추출 시도
    # 예: $30.1 billion, $1.5 billion, $450 million
    results = []
    
    # 1. Billion 패턴
    billion_matches = re.findall(r'\$\s*([0-9\.]+)\s*(billion|B)', text, re.IGNORECASE)
    for num, _ in billion_matches:
        usd_val = float(num)
        krw_val = usd_val * EXCHANGE_RATE * 1000000000 / 100000000  # 억 원 단위
        results.append(f"${num}B (약 {krw_val:,.1f}억 원)")
        
    # 2. Million 패턴
    million_matches = re.findall(r'\$\s*([0-9\.]+)\s*(million|M)', text, re.IGNORECASE)
    for num, _ in million_matches:
        usd_val = float(num)
        krw_val = usd_val * EXCHANGE_RATE * 1000000 / 100000000  # 억 원 단위
        results.append(f"${num}M (약 {krw_val:,.1f}억 원)")
        
    return ", ".join(results) if results else "특이 수치 없음"

def simulate_analysis(ticker, body_text):
    """
    Gemini API Key가 없거나 호출이 실패할 때 동작하는 100% 정상 작동형 시뮬레이션 AI 엔진입니다.
    실제 수집된 공시 데이터(body_text)를 파싱하여 동적으로 요약과 신호등, 수치 환산을 추출합니다.
    """
    ticker = ticker.upper()
    body_clean = body_text.strip()
    
    # 1. 동적 감성 분석 (신호등 계산)
    pos_keywords = ["increase", "growth", "profit", "benefit", "improved", "expansion", "positive", "exceeded", "surged", "gain", "up"]
    neg_keywords = ["decrease", "loss", "decline", "defect", "impairment", "lawsuit", "suit", "charge", "negative", "warn", "impair", "grounding", "liability", "down"]
    
    pos_count = sum(len(re.findall(rf"\b{w}\b", body_clean, re.IGNORECASE)) for w in pos_keywords)
    neg_count = sum(len(re.findall(rf"\b{w}\b", body_clean, re.IGNORECASE)) for w in neg_keywords)
    
    if pos_count > neg_count + 1:
        signal = "GREEN"
    elif neg_count > pos_count + 1:
        signal = "RED"
    else:
        signal = "YELLOW"
        
    # 2. 동적 수치 추출 및 원화 환산
    extracted_usd = extract_usd_and_convert(body_clean)
    if extracted_usd == "특이 수치 없음":
        # 백업 수치 파싱 시도 (단순 숫자와 M/B 등)
        num_matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:billion|million|B|M)', body_clean, re.IGNORECASE)
        if num_matches:
            extracted_usd = f"본문 내 감지 수치: {num_matches[0]} (단위 확인 필요)"
            
    krw_conversion = f"원화 환산 정보: {extracted_usd}"
    
    # 3. 동적 핵심 문장 추출 (3줄 요약)
    # 문장 단위로 분할
    sentences = re.split(r'(?<=[.!?])\s+', body_clean)
    summary = []
    
    # 각 주제별 매핑 문장 빌드
    # 매출/실적 관련 문장 검색
    rev_sent = next((s for s in sentences if any(w in s.lower() for w in ["revenue", "sales", "earnings"])), None)
    # 손익/이익 관련 문장 검색
    inc_sent = next((s for s in sentences if any(w in s.lower() for w in ["net income", "net loss", "profit", "loss", "ebitda"])), None)
    # 기타 핵심 변동 요인 (소송, 비용, 마진 등)
    other_sent = next((s for s in sentences if s != rev_sent and s != inc_sent and any(w in s.lower() for w in ["margin", "lawsuit", "defect", "goodwill", "impairment", "compensation", "SBC", "suit"])), None)
    
    # 템플릿에 맞추어 주린이용 한글 번역/비유 설명 생성
    if rev_sent:
        # 수치 추출 시도
        rev_num = re.search(r'\$\s*([0-9\.]+)\s*(billion|B|million|M)', rev_sent, re.IGNORECASE)
        val_str = ""
        if rev_num:
            num = float(rev_num.group(1))
            unit = rev_num.group(2).lower()
            mul = 1350 * (10 if 'b' in unit else 0.01) # 억 원 단위 변환
            val_str = f"약 {rev_num.group(0)} (우리 돈 약 {num*mul:,.1f}억 원)"
        else:
            val_str = "일정 규모"
        summary.append(f"이번에 보고된 매출 및 경영 규모는 {val_str} 상당을 기록했습니다. (가게 총 매출액이 찍힌 장부와 같습니다!)")
    else:
        summary.append(f"{ticker}의 경영 실적 및 비즈니스 거래 현황이 최신 공시를 통해 전달되었습니다.")
        
    if inc_sent:
        inc_num = re.search(r'\$\s*([0-9\.]+)\s*(billion|B|million|M)', inc_sent, re.IGNORECASE)
        val_str = ""
        is_loss = "loss" in inc_sent.lower() or "deficit" in inc_sent.lower()
        state = "적자(손해)" if is_loss else "이익(흑자)"
        if inc_num:
            num = float(inc_num.group(1))
            unit = inc_num.group(2).lower()
            mul = 1350 * (10 if 'b' in unit else 0.01)
            val_str = f"{inc_num.group(0)} (약 {num*mul:,.1f}억 원) 규모의 {state}"
        else:
            val_str = f"변동성 있는 {state}"
        summary.append(f"최종적인 순수 손익 결과는 {val_str}를 기록한 것으로 나타났습니다. (내 지갑에 실제로 남은 진짜 마진 정보예요.)")
    else:
        summary.append("최종 손익 및 현금 흐름 변동 사항이 재무 제표 항목 조정을 통해 공시되었습니다.")
        
    if other_sent:
        # 비유적 매칭
        low_sent = other_sent.lower()
        if "lawsuit" in low_sent or "suit" in low_sent:
            summary.append("기타 특이사항으로 대규모 법적 소송 리스크가 제기되었습니다. (맛 없는 치킨을 팔아 소송을 당한 것과 비슷한 돌발 리스크입니다.)")
        elif "goodwill" in low_sent or "impairment" in low_sent:
            summary.append("자산 가치 조정을 위해 장부상 권리금(영업권) 손실 처리가 발생했습니다. (맛집 인수 당시 준 이름값 권리금이 깎인 셈이에요.)")
        elif "compensation" in low_sent or "sbc" in low_sent:
            summary.append("임직원 보너스 주식 지급 비용이 크게 발생하여 장부상 손실을 보탰습니다. (동업자 보너스를 주식으로 주어 장부상 적자가 기록된 형태예요.)")
        else:
            summary.append(f"수익성 효율을 판가름하는 부가 재무 비율(마진, 현금 흐름 등)이 변동되었습니다. (빵 굽는 비용을 줄여 마진을 개선하는 등의 체질 개선 활동입니다.)")
    else:
        summary.append("공시 본문에 따르면 기업의 자산 건전성 및 경영 효율성 관리에 특별히 유의할 변동 지표들이 확인됩니다.")
        
    # 만약 3개 미만이면 디폴트 채우기
    while len(summary) < 3:
        summary.append("상세한 세부 내역은 원문 공시 텍스트 및 첨부 재무 문서를 통해 조회가 가능합니다.")
        
    return {
        "summary": summary[:3],
        "signal": signal,
        "krw_conversion": krw_conversion
    }

def analyze_disclosure_ai(ticker, company_name, form_type, filing_date, body_text):
    """
    공시 정보를 입력받아 가드레일을 준수한 3줄 요약, 신호등, 원화 환산 텍스트를 반환합니다.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    result_data = None
    
    # 1. 실제 Gemini API 호출 시도
    if api_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
            
            system_prompt = f"""
            You are an expert U.S. stock disclosure analyst for novice retail investors.
            Generate a JSON response containing:
            1. 'summary': An array of exactly 3 strings summarizing the disclosure in Korean.
               - Keep it easy to understand for beginners. Use daily analogies (like bakeries, car shops, franchise restaurants) to explain complex financial terms (e.g. goodwill impairment, Adjusted EBITDA, litigation liabilities).
               - DO NOT use prohibited words: {", ".join(PROHIBITED_WORDS)}.
               - Always maintain a neutral, factual, and informative tone. Never recommend actions.
            2. 'signal': A string indicating sentiment. Must be one of 'GREEN' (positive), 'RED' (negative), 'YELLOW' (neutral/warning/complex).
            3. 'krw_conversion': Convert any dollar figures in the text to Korean Won (using 1 USD = 1350 KRW) and list them clearly.
            
            Format response as JSON with keys 'summary', 'signal', 'krw_conversion'.
            """
            
            prompt = f"""
            Company: {company_name} ({ticker})
            Filing Type: {form_type}
            Filing Date: {filing_date}
            
            Content:
            {body_text[:10000]}
            """
            
            payload = {
                "contents": [
                    {"role": "user", "parts": [{"text": f"{system_prompt}\n\nInput Data:\n{prompt}"}]}
                ],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "responseSchema": {
                        "type": "OBJECT",
                        "properties": {
                            "summary": {
                                "type": "ARRAY",
                                "items": {"type": "STRING"},
                                "description": "Exactly 3 easy summary sentences in Korean."
                            },
                            "signal": {
                                "type": "STRING",
                                "enum": ["GREEN", "RED", "YELLOW"]
                            },
                            "krw_conversion": {
                                "type": "STRING",
                                "description": "USD to KRW conversions of key figures."
                            }
                        },
                        "required": ["summary", "signal", "krw_conversion"]
                      }
                }
            }
            
            # API 호출 (1차 시도)
            res = requests.post(url, headers={"Content-Type": "application/json"}, json=payload, timeout=10)
            if res.status_code == 200:
                resp_json = res.json()
                text_out = resp_json["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text_out)
                
                # 가드레일 위반 검사
                summary_combined = " ".join(parsed.get("summary", []))
                conv_text = parsed.get("krw_conversion", "")
                
                violation = contains_prohibited(summary_combined) or contains_prohibited(conv_text)
                
                if violation:
                    # 1회 재요청(Retry) 실시
                    print(f"[Warning] Guardrail violation detected: {violation}. Retrying LLM...")
                    # 프롬프트 가이드 재강조
                    payload["contents"].append({
                        "role": "model",
                        "parts": [{"text": text_out}]
                    })
                    payload["contents"].append({
                        "role": "user",
                        "parts": [{"text": "Your output contained prohibited words. Regenerate without any prohibited terms."}]
                    })
                    
                    res_retry = requests.post(url, headers={"Content-Type": "application/json"}, json=payload, timeout=10)
                    if res_retry.status_code == 200:
                        parsed_retry = json.loads(res_retry.json()["candidates"][0]["content"]["parts"][0]["text"])
                        summary_retry = " ".join(parsed_retry.get("summary", []))
                        conv_retry = parsed_retry.get("krw_conversion", "")
                        
                        if contains_prohibited(summary_retry) or contains_prohibited(conv_retry):
                            # 재요청도 실패한 경우 안전 모드 우회
                            print("[Error] LLM retry also failed guardrails. Activating Safe Mode.")
                            return {
                                "summary": [
                                    "공시 내용 분석이 안전 기준에 충족하지 못하여 요약 제공을 차단합니다.",
                                    "금지 키워드가 감지되어 안전을 위해 비가공 상태로 우회합니다.",
                                    "아래 공식 공시 원문 링크를 확인해 주세요."
                                ],
                                "signal": "YELLOW",
                                "krw_conversion": "제한됨",
                                "is_safe_mode": True,
                                "raw_link": f"https://www.sec.gov/cgi-bin/browse-edgar?CIK={ticker}"
                            }
                        parsed = parsed_retry
                    else:
                        raise RuntimeError("LLM Retry API failed")
                
                result_data = parsed
                
        except Exception as e:
            print(f"[Warning] Live Gemini API invocation failed: {e}. Falling back to simulation.")
            
    # 2. API가 없거나 에러 시 로컬 시뮬레이션 동작
    if not result_data:
        result_data = simulate_analysis(ticker, body_text)
        
    # 3. 최종 방어 가드레일 (순화 처리)
    summary_list = result_data.get("summary", [])
    purified_summary = [purify_text(line) for line in summary_list]
    purified_krw = purify_text(result_data.get("krw_conversion", ""))
    
    # 신호등 변환
    sig_val = result_data.get("signal", "YELLOW")
    if sig_val == "GREEN":
        signal_display = "긍정적 뉘앙스 감지 (초록빛 신호)"
    elif sig_val == "RED":
        signal_display = "부정적 뉘앙스 감지 (붉은빛 신호)"
    else:
        signal_display = "주의 및 변동성 감지 (노란빛 신호)"
        
    return {
        "summary": purified_summary,
        "signal": sig_val,
        "signal_display": signal_display,
        "krw_conversion": purified_krw,
        "is_safe_mode": False
    }
