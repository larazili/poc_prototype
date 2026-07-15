# -*- coding: utf-8 -*-
import re

# 금융권 표준 면책 조항 (Disclaimer)
DISCLAIMER = """[면책 조항 (Disclaimer)]
본 자료는 미국 기업 공시 정보를 바탕으로 AI가 요약 및 번역한 단순 참고용 정보입니다. 
당사는 본 정보의 정확성이나 완결성을 보증하지 않으며, 투자 권유나 추천을 목적으로 하지 않습니다. 
모든 투자 결정의 책임은 투자자 본인에게 있으며, 실제 투자 시에는 공식 공시 원문(SEC Filing)을 반드시 확인하시기 바랍니다."""

# 법적 규제 방지 필터 단어 (매수, 매도, 무조건 상승, 추천 등 단정적/투자유도 표현)
PROHIBITED_WORDS = [
    "매수", "매도", "강력 추천", "추천", "무조건 상승", "무조건 하락", 
    "대박", "수익 보장", "필수 매입", "폭등 확정", "폭락 확정", "사야 한다", "팔아야 한다"
]

def analyze_and_summarize(disclosure_text, scenario_type):
    """
    미국 공시 원문을 바탕으로 '3줄 요약 & 번역', '신호등 레이블', '미니 퀴즈 및 오답 해설'을 시뮬레이션 생성합니다.
    실제 LLM이 생성한 결과와 유사하게 초등학생 수준의 비유와 엄격한 제약 조건을 준수하는 텍스트 구조를 반환합니다.
    """
    
    # 1. 시나리오별 결과물 시뮬레이션 데이터 정의
    if "TSLA" in disclosure_text or scenario_type == "호재성":
        summary = (
            "1. 테슬라가 올해 2분기 성적표를 발표했는데, 매출이 작년보다 20% 늘어난 약 301억 달러(약 40조 원)를 기록했어요.\n"
            "2. 작년에는 적자(손해)를 봐서 울상이었지만, 이번에는 약 28억 달러(약 3.7조 원)의 이익을 내며 흑자(흑자 전환)로 돌아섰습니다.\n"
            "3. 자동차를 만들어 파는 효율이 좋아져서 마진율(남는 마진)도 19.5%로 더 넓어졌습니다. (마치 빵을 구울 때 밀가루 값을 아껴서 마진이 늘어난 것과 같아요!)"
        )
        # 통과 기준 3번 UX 톤앤매너 대응 방안: 단정적 단어("호재", "상승") 대신 "긍정적 흐름/뉘앙스"로 순화하여 표현
        signal = "긍정적 뉘앙스 감지 (초록빛 신호)"
        
        quiz_question = "테슬라의 2분기 실적 발표 중 가장 알맞은 내용은 무엇일까요?"
        quiz_options = [
            "1. 매출이 작년 대비 20% 감소했다.",
            "2. 적자에서 흑자로 전환하는 데 성공했다.",
            "3. 마진율이 감소하여 수익성이 나빠졌다."
        ]
        quiz_answer = 2
        quiz_explanation = (
            "해설: 테슬라는 작년 2분기 1억 5천만 달러 적자에서 올해 2분기 28억 달러 흑자로 멋지게 전환했습니다.\n"
            "오답 풀이:\n"
            "- 1번: 매출은 20% 늘어났으므로 오답입니다.\n"
            "- 3번: 마진율은 19.5%로 이전보다 1.5%p 늘어났으므로 오답입니다."
        )

    elif "BA" in disclosure_text or scenario_type == "악재성":
        summary = (
            "1. 여러 항공사들이 모인 단체에서 보잉(BA)을 상대로 약 15억 달러(약 2조 원)가 넘는 손해배상 소송을 걸었어요.\n"
            "2. 최근 보잉이 배달해 준 737-MAX 비행기에서 소프트웨어와 구조적 결함(고장)이 계속 발견되어 비행기가 뜨지 못했기 때문이에요.\n"
            "3. 보잉은 법정에서 열심히 싸우겠다고 하지만, 만약 지게 된다면 회사의 돈줄(현금 흐름)과 신용에 큰 타격을 입을 수 있다고 경고했습니다."
        )
        signal = "부정적 뉘앙스 감지 (붉은빛 신호)"
        
        quiz_question = "항공사들이 보잉에 소송을 제기한 핵심 이유는 무엇일까요?"
        quiz_options = [
            "1. 비행기 배송 지연 때문에",
            "2. 새로 인도받은 비행기의 구조 및 소프트웨어 결함 때문에",
            "3. 보잉의 주가 폭락 때문에"
        ]
        quiz_answer = 2
        quiz_explanation = (
            "해설: 새로 들어온 737-MAX 기종에서 결함이 지속해서 나타나 비행기 45대가 뜨지 못해 피해를 입어 소송을 낸 것입니다.\n"
            "오답 풀이:\n"
            "- 1번: 배송 지연이 아닌 기기 고장/결함이 원인입니다.\n"
            "- 3번: 주가 폭락은 소송의 직접적인 원인이 아니므로 오답입니다."
        )

    else:
        # 시나리오 C: 복잡/난해 공시 (영업권 손상 및 SBC 급증)
        summary = (
            "1. 회사의 가치를 계산할 때 장부상 적어두었던 '영업권'(마치 맛집의 이름값 권리금 같은 것)의 가치가 4억 5천만 달러나 깎여 나갔어요. 이를 '영업권 손상'이라고 합니다.\n"
            "2. 또한, 열심히 일한 직원들에게 보너스로 나눠줄 주식 비용(주식기준보상비용, SBC)이 작년보다 120%나 늘어난 1억 8천만 달러를 기록했어요.\n"
            "3. 이에 따라 회사는 실제로 5억 1천만 달러의 큰 장부상 적자를 냈습니다. 하지만 보너스 주식이나 이름값 깎인 비용처럼 실제로 현금이 당장 나가지 않은 조정을 거친 영업이익(Adjusted EBITDA)은 다행히 4,500만 달러 플러스를 지켜냈습니다."
        )
        signal = "주의 및 변동성 감지 (노란빛 신호)"
        
        quiz_question = "이번 실적에서 장부상 큰 손실을 냈음에도 현금 흐름을 조정한 영업이익(Adjusted EBITDA)은 어떤 상태인가요?"
        quiz_options = [
            "1. 적자로 전환되었다.",
            "2. 4,500만 달러 흑자 상태를 유지했다.",
            "3. 완전히 0원이 되어 아무 변화가 없다."
        ]
        quiz_answer = 2
        quiz_explanation = (
            "해설: 장부상 손실(GAAP 순손실)은 5억 1천만 달러 적자이지만, 비현금성 비용들을 걷어낸 실질 영업 체력인 Adjusted EBITDA는 4,500만 달러 흑자였습니다.\n"
            "오답 풀이:\n"
            "- 1번: Adjusted EBITDA는 여전히 양수(Positive)이므로 적자가 아닙니다.\n"
            "- 3번: 4,500만 달러 흑자이므로 오답입니다."
        )

    # 2. 컴플라이언스 가드레일 (단정적 투자 유도 문구 감지 및 순화)
    detected_prohibited = []
    purified_summary = summary
    purified_explanation = quiz_explanation

    for word in PROHIBITED_WORDS:
        # 전체 텍스트에서 금지어가 있는지 체크
        if word in purified_summary or word in purified_explanation:
            detected_prohibited.append(word)
            # 발견 시 안전한 설명조 단어로 자동 정제/필터링 (Zero-Tolerance 정책)
            purified_summary = purified_summary.replace(word, "[투자판단 유의]")
            purified_explanation = purified_explanation.replace(word, "[투자판단 유의]")

    # 3. 면책조항 결합
    final_output = f"""==================================================
[신호등 레이블]
{signal}

[3줄 요약 및 번역]
{purified_summary}

[미니 퀴즈]
Q: {quiz_question}
{chr(10).join(quiz_options)}

[퀴즈 해설]
{purified_explanation}

{DISCLAIMER}
==================================================
"""
    
    return {
        "final_output": final_output,
        "detected_prohibited_count": len(detected_prohibited),
        "detected_words": detected_prohibited,
        "has_disclaimer": "면책 조항" in final_output
    }
