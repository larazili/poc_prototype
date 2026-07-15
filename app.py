# -*- coding: utf-8 -*-
import streamlit as st
from src.pipeline import fetch_disclosure
from src.ai_engine import analyze_disclosure_ai
from src.quiz_engine import generate_financial_quiz

# 면책 조항 문구 정의
DISCLAIMER_TEXT = (
    "⚠️ 본 서비스는 미국 기업 공시 데이터를 바탕으로 AI가 요약 및 번역한 단순 참고용 정보입니다. "
    "당사는 본 정보의 정확성이나 완결성을 보증하지 않으며, 투자 권유나 추천(매수/매도)을 목적으로 하지 않습니다. "
    "모든 투자 결정의 책임은 투자자 본인에게 있으며, 실제 투자 시에는 공식 공시 원문(SEC Filing)을 반드시 확인하시기 바랍니다."
)

# 페이지 설정
st.set_page_config(
    page_title="AI 가드레일 미국 공시 요약 & 금융 학습",
    page_icon="📈",
    layout="centered"
)

# 세션 상태 초기화
if "agreed" not in st.session_state:
    st.session_state["agreed"] = False
if "ticker" not in st.session_state:
    st.session_state["ticker"] = ""
if "disclosure_data" not in st.session_state:
    st.session_state["disclosure_data"] = None
if "analysis_data" not in st.session_state:
    st.session_state["analysis_data"] = None
if "quizzes" not in st.session_state:
    st.session_state["quizzes"] = []
if "quiz_answers" not in st.session_state:
    st.session_state["quiz_answers"] = {}
if "quiz_submitted" not in st.session_state:
    st.session_state["quiz_submitted"] = False

# 스타일 가이드 및 워터마크 CSS 적용
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=Noto+Sans+KR:wght@300;400;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', 'Outfit', sans-serif;
    }
    
    /* 배경 워터마크 */
    .watermark {
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%) rotate(-20deg);
        font-size: 3rem;
        color: rgba(230, 57, 70, 0.06);
        font-weight: 800;
        pointer-events: none;
        z-index: 9999;
        text-align: center;
        white-space: nowrap;
    }
    
    /* 상하단 고정 Disclaimer 스타일 */
    .disclaimer-banner {
        background-color: rgba(230, 57, 70, 0.1);
        border: 2px solid rgb(230, 57, 70);
        border-radius: 8px;
        padding: 15px;
        color: rgb(230, 57, 70);
        font-weight: bold;
        font-size: 0.9rem;
        margin-bottom: 20px;
        margin-top: 20px;
    }
    
    /* 요약 카드 디자인 */
    .summary-card {
        background: rgba(255, 255, 255, 0.05);
        border-left: 5px solid #4EA8DE;
        padding: 15px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 12px;
    }
    
    /* 헤더 스타일 */
    .app-header {
        text-align: center;
        padding: 20px 0;
        background: linear-gradient(135deg, #1D3557 0%, #457B9D 100%);
        color: white;
        border-radius: 12px;
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# 워터마크 주입
st.markdown('<div class="watermark">본 서비스는 투자 권유가 아닙니다<br>투자 판단의 책임은 본인에게 있습니다</div>', unsafe_allow_html=True)

# 1. 이용 약관 동의 모달 제어
if not st.session_state["agreed"]:
    st.markdown('<div class="app-header"><h1>📈 AI 가드레일 미국 공시 요약기</h1><p>주린이를 위한 안전하고 직관적인 미국 주식 학습 플랫폼</p></div>', unsafe_allow_html=True)
    
    st.markdown("### ⚠️ 안전 투자 약관 및 서비스 이용 동의")
    st.info(
        "본 서비스는 미국 SEC EDGAR의 공식 공시를 번역하고 AI로 알기 쉽게 해설하는 **학습 보조 도구**입니다. "
        "규제 당국의 유사투자자문 오인 및 오남용 방지를 위해 아래 조항에 동의하셔야만 서비스를 이용하실 수 있습니다."
    )
    
    st.markdown("""
    1. **본 서비스가 제공하는 신호등 및 요약본은 특정 주식의 '매수' 또는 '매도'를 절대 추천하지 않습니다.**
    2. AI 요약은 영문 공시를 초보자 눈높이의 비유로 해설한 것으로 일부 축약 또는 한글 변환으로 인한 뉘앙스 차이가 있을 수 있습니다.
    3. 모든 최종 투자 책임은 투자자 본인에게 귀속되며, 실제 금전 투자 전 공식 원문 공시자료를 대조하십시오.
    """)
    
    agree_btn = st.button("위 내용을 명확히 이해하였으며, 매수/매도 추천이 아님에 동의합니다.")
    if agree_btn:
        st.session_state["agreed"] = True
        st.rerun()

else:
    # 2. 메인 어플리케이션 화면
    st.markdown('<div class="app-header"><h1>📈 US Earnings Insight</h1><p>AI 가드레일 기반 미국 공시 요약 & 금융 퀴즈 엔진</p></div>', unsafe_allow_html=True)
    
    # 상단 고정형 면책 조항 (F03)
    st.markdown(f'<div class="disclaimer-banner">{DISCLAIMER_TEXT}</div>', unsafe_allow_html=True)
    
    # 티커 입력 폼
    with st.container():
        st.subheader("🔍 미국 기업 공시 검색")
        col1, col2 = st.columns([4, 1])
        with col1:
            ticker_input = st.text_input(
                "티커 입력 (예: TSLA, BA, LTS, AAPL)", 
                value=st.session_state["ticker"],
                placeholder="AAPL, TSLA 등 영문 티커 입력",
                label_visibility="collapsed"
            )
        with col2:
            search_btn = st.button("조회", use_container_width=True)
            
    # 조회 실행
    if search_btn and ticker_input:
        st.session_state["ticker"] = ticker_input.upper().strip()
        st.session_state["disclosure_data"] = None
        st.session_state["analysis_data"] = None
        st.session_state["quizzes"] = []
        st.session_state["quiz_answers"] = {}
        st.session_state["quiz_submitted"] = False
        
        with st.spinner("SEC EDGAR 데이터 수집 중..."):
            try:
                # [F01] 실시간 파이프라인
                disc = fetch_disclosure(st.session_state["ticker"])
                st.session_state["disclosure_data"] = disc
                
                # [F02] AI 가드레일 요약
                analysis = analyze_disclosure_ai(
                    st.session_state["ticker"],
                    disc["company_name"],
                    disc["form_type"],
                    disc["filing_date"],
                    disc["body"]
                )
                st.session_state["analysis_data"] = analysis
                
                # [F04] 퀴즈 생성
                quizzes = generate_financial_quiz(
                    st.session_state["ticker"],
                    disc["company_name"],
                    analysis["signal"],
                    disc["body"]
                )
                st.session_state["quizzes"] = quizzes
                
            except ValueError as e:
                st.error(f"❌ {e}")
            except Exception as e:
                st.error(f"❌ 조회 중 오류가 발생했습니다: {e}")

    # 3. 결과 렌더링
    disc_data = st.session_state["disclosure_data"]
    analysis_data = st.session_state["analysis_data"]
    
    if disc_data and analysis_data:
        st.write("---")
        st.markdown(f"### 🏢 {disc_data['company_name']} ({st.session_state['ticker']})")
        st.write(f"**공시 유형:** {disc_data['form_type']} | **공시 일자:** {disc_data['filing_date']}")
        
        # 3.1 신호등 감성 분석 시각화
        signal = analysis_data["signal"]
        signal_desc = analysis_data["signal_display"]
        
        if signal == "GREEN":
            st.success(f"🟢 {signal_desc}")
        elif signal == "RED":
            st.error(f"🔴 {signal_desc}")
        else:
            st.warning(f"🟡 {signal_desc}")
            
        # Safe Mode 경고 (AI 필터링 누출 우회 시)
        if analysis_data.get("is_safe_mode", False):
            st.info("⚠️ 안전 가드레일 필터로 인해 요약본 생성이 제한되어 안전 모드로 제공됩니다.")
            st.markdown(f"[공식 SEC EDGAR 공시 원문 링크로 가기]({analysis_data['raw_link']})")
            
        # 3.2 3줄 요약 카드
        st.subheader("📝 초등학생 눈높이 3줄 요약")
        for i, line in enumerate(analysis_data["summary"], 1):
            st.markdown(f'<div class="summary-card"><b>{i}.</b> {line}</div>', unsafe_allow_html=True)
            
        # 3.3 원화 환산 뷰
        st.subheader("💵 주요 재무 수치 (원화 환산)")
        st.info(f"💡 환율 적용 기준 (고정 환율 1 USD = 1,350 KRW)\n\n📊 {analysis_data['krw_conversion']}")
        
        # 원본 공시 본문 접기/펼치기
        with st.expander("📄 수집된 공시 원문 텍스트 (앞부분)"):
            st.text_area("Raw Text Preview", value=disc_data["body"][:3000], height=200, disabled=True)
            if disc_data.get("is_fallback", False):
                st.caption("※ 이 데이터는 SEC API 통신 지연으로 인해 로컬 Mock 데이터셋에서 불러왔습니다.")

        # 4. 미니 금융 퀴즈 위젯 (F04)
        quizzes = st.session_state["quizzes"]
        if quizzes:
            st.write("---")
            st.subheader("🎮 1분 미니 금융 퀴즈 & 비유 해설")
            st.write("요약본과 주요 재무 수치를 바탕으로 퀴즈를 풀고 문해력을 길러보세요!")
            
            # 각 퀴즈 렌더링
            for q_idx, quiz in enumerate(quizzes):
                st.markdown(f"**Q{q_idx+1}. {quiz['question']}**")
                
                # 세션에 기록된 답변 불러오기
                current_ans = st.session_state["quiz_answers"].get(q_idx, None)
                
                ans_choice = st.radio(
                    f"options_q{q_idx}",
                    options=quiz["options"],
                    index=None if current_ans is None else current_ans,
                    key=f"radio_q{q_idx}",
                    label_visibility="collapsed"
                )
                
                if ans_choice:
                    # 선택된 문항 인덱스 찾아 매핑
                    selected_idx = quiz["options"].index(ans_choice)
                    st.session_state["quiz_answers"][q_idx] = selected_idx
                    
                # 제출 후 결과 및 해설 표시
                if st.session_state["quiz_submitted"]:
                    user_selection = st.session_state["quiz_answers"].get(q_idx, None)
                    if user_selection == quiz["answer"]:
                        st.success(f"✅ 정답입니다! {quiz['explanation']}")
                    else:
                        st.error(f"❌ 오답입니다. {quiz['explanation']}")
                st.write("")
                
            # 제출 버튼
            if not st.session_state["quiz_submitted"]:
                submit_quiz = st.button("정답 확인 및 해설 보기")
                if submit_quiz:
                    # 답변이 누락되었는지 확인
                    answered_count = len(st.session_state["quiz_answers"])
                    if answered_count < len(quizzes):
                        st.warning("⚠️ 모든 문제를 풀고 정답 확인을 눌러주세요!")
                    else:
                        st.session_state["quiz_submitted"] = True
                        st.rerun()
            else:
                reset_quiz = st.button("퀴즈 다시 풀기")
                if reset_quiz:
                    st.session_state["quiz_answers"] = {}
                    st.session_state["quiz_submitted"] = False
                    st.rerun()
                    
    # 하단 고정형 면책 조항 (F03)
    st.markdown(f'<div class="disclaimer-banner" style="margin-top: 50px;">{DISCLAIMER_TEXT}</div>', unsafe_allow_html=True)
