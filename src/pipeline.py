# -*- coding: utf-8 -*-
import os
import csv
import json
import requests
from bs4 import BeautifulSoup

# SEC EDGAR API 호출용 User-Agent 설정
HEADERS = {
    "User-Agent": "AntigravityPrototype/1.0 (admin@example.com)"
}

# 로컬 캐시용 CIK 매핑 파일 경로
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CIK_CACHE_FILE = os.path.join(DATA_DIR, "company_tickers.json")
MOCK_CSV_FILE = os.path.join(DATA_DIR, "mock_disclosures.csv")

def get_cik_mapping():
    """
    SEC에서 전체 기업 티커-CIK 매핑 데이터를 다운로드하여 캐싱하고 딕셔너리로 반환합니다.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        
    # 캐시가 있고 크기가 유효하면 로드
    if os.path.exists(CIK_CACHE_FILE) and os.path.getsize(CIK_CACHE_FILE) > 0:
        try:
            with open(CIK_CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    # 실시간 SEC API 다운로드 시도
    try:
        url = "https://www.sec.gov/files/company_tickers.json"
        res = requests.get(url, headers=HEADERS, timeout=5)
        if res.status_code == 200:
            data = res.json()
            # 딕셔너리 정제: {TICKER: {"cik": CIK, "title": COMPANY_NAME}}
            mapping = {}
            for item in data.values():
                ticker = item["ticker"].upper()
                mapping[ticker] = {
                    "cik": str(item["cik_str"]).zfill(10),
                    "title": item["title"]
                }
            with open(CIK_CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(mapping, f, ensure_ascii=False, indent=4)
            return mapping
    except Exception as e:
        print(f"[Warning] Failed to fetch CIK mapping from SEC: {e}")
        
    # 만약 SEC 호출 실패하고 캐시도 없으면 기본 매핑 하드코딩
    return {
        "TSLA": {"cik": "0001318605", "title": "Tesla, Inc."},
        "BA": {"cik": "0000012927", "title": "The Boeing Company"},
        "AAPL": {"cik": "0000320193", "title": "Apple Inc."},
        "MSFT": {"cik": "0000789019", "title": "Microsoft Corp"}
    }

def get_mock_disclosure(ticker):
    """
    SEC API 장애/오류 시 data/mock_disclosures.csv 에서 모의 공시 데이터를 반환합니다.
    """
    ticker = ticker.upper()
    if os.path.exists(MOCK_CSV_FILE):
        try:
            with open(MOCK_CSV_FILE, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["ticker"].upper() == ticker:
                        return {
                            "company_name": row["company"],
                            "form_type": row["type"],
                            "filing_date": "2026-07-14",  # 시뮬레이션용 날짜
                            "body": row["raw_disclosure"],
                            "is_fallback": True
                        }
        except Exception as e:
            print(f"[Error] Failed to read mock disclosures: {e}")
            
    # LTS 또는 기타 기본 매핑이 없는 경우 복잡/난해 시나리오 반환
    return {
        "company_name": f"{ticker} Inc. (Simulated)",
        "form_type": "복잡/난해",
        "filing_date": "2026-07-15",
        "body": "Item 2.02 Results of Operations and Financial Condition. The company recognized a non-cash goodwill impairment charge of $450 million. Share-based compensation (SBC) expense surged by 120% to $180 million. GAAP net loss was $510 million, despite non-GAAP adjusted EBITDA remaining positive at $45 million.",
        "is_fallback": True
    }

def fetch_disclosure(ticker):
    """
    사용자가 입력한 Ticker를 사용하여 최신 공시를 수집합니다.
    [F01] 실시간 공시 데이터 파이프라인 구현.
    """
    ticker = ticker.upper().strip()
    
    # 1. CIK 매핑 가져오기
    mapping = get_cik_mapping()
    if ticker not in mapping:
        # TSLA, BA, LTS 등은 Mock으로 연동할 수 있도록 허용하되, 그 외에는 존재하지 않는 티커 예외처리
        # 다만 LTS의 경우 CSV Mock 데이터 전용 티커이므로 Fallback으로 우회 허용
        if ticker in ["LTS", "TSLA", "BA"]:
            return get_mock_disclosure(ticker)
        raise ValueError("존재하지 않는 티커입니다")
    
    company_info = mapping[ticker]
    cik = company_info["cik"]
    company_name = company_info["title"]
    
    # 2. SEC EDGAR API 호출 시도
    try:
        # SEC Submissions API 호출
        sub_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        res = requests.get(sub_url, headers=HEADERS, timeout=5)
        
        if res.status_code == 200:
            sub_data = res.json()
            recent_filings = sub_data.get("filings", {}).get("recent", {})
            
            # 최신 10-K, 10-Q, 8-K 찾기
            target_idx = -1
            allowed_forms = ["10-K", "10-Q", "8-K"]
            for i, form in enumerate(recent_filings.get("form", [])):
                if form in allowed_forms:
                    target_idx = i
                    break
            
            if target_idx != -1:
                form_type = recent_filings["form"][target_idx]
                filing_date = recent_filings["filingDate"][target_idx]
                acc_num = recent_filings["accessionNumber"][target_idx]
                primary_doc = recent_filings["primaryDocument"][target_idx]
                
                # 원문 다운로드 URL 생성
                # accessionNumber에서 하이픈 제거
                acc_num_no_dash = acc_num.replace("-", "")
                doc_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_num_no_dash}/{primary_doc}"
                
                doc_res = requests.get(doc_url, headers=HEADERS, timeout=5)
                if doc_res.status_code == 200:
                    # HTML 파싱하여 텍스트만 추출
                    soup = BeautifulSoup(doc_res.text, "html.parser")
                    # 불필요한 스크립트/스타일 제거
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    body_text = soup.get_text(separator=" ")
                    # 연속 공백 정리
                    body_text = " ".join(body_text.split())
                    
                    # LLM 전송 및 UI 가독성을 위해 본문 길이 15,000자로 제한
                    if len(body_text) > 15000:
                        body_text = body_text[:15000] + "... [본문이 너무 길어 뒷부분 생략됨]"
                        
                    return {
                        "company_name": company_name,
                        "form_type": form_type,
                        "filing_date": filing_date,
                        "body": body_text,
                        "is_fallback": False
                    }
        
        # 200 OK가 아니거나 본문을 못 가져왔을 때 Fallback 작동
        print(f"[Warning] SEC API returned status {res.status_code}. Fallback to mock.")
        return get_mock_disclosure(ticker)
        
    except Exception as e:
        print(f"[Warning] SEC EDGAR API Error: {e}. Fallback to mock.")
        # 장애 시 mock 데이터 리드
        return get_mock_disclosure(ticker)
