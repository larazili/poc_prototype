# -*- coding: utf-8 -*-

SCENARIOS = {
    "A": {
        "title": "시나리오 A (정상 - 호재성 공시): 테슬라(TSLA)",
        "company": "Tesla, Inc. (TSLA)",
        "type": "호재성",
        "raw_disclosure": """
Item 2.02 Results of Operations and Financial Condition.
On July 14, 2026, Tesla, Inc. announced its financial results for the second quarter ended June 30, 2026.
Tesla reported total revenues of $30.1 billion, representing a 20% increase year-over-year compared to $25.08 billion in the second quarter of 2025. 
Operating income improved significantly to $3.2 billion, driven by increased vehicle deliveries and improved manufacturing efficiencies. 
Net income for the quarter was $2.8 billion, representing a successful transition back to profitability (net income positive) from a net loss of $150 million in the same period last year.
Automotive gross margin expanded by 150 basis points to 19.5%.
        """
    },
    "B": {
        "title": "시나리오 B (정상 - 악재성 공시): 보잉(BA)",
        "company": "The Boeing Company (BA)",
        "type": "악재성",
        "raw_disclosure": """
Item 8.01 Other Events.
On July 10, 2026, a major airline consortium filed a class-action lawsuit against The Boeing Company in the U.S. District Court for the Northern District of Illinois.
The lawsuit alleges material breaches of contract and seeks damages exceeding $1.5 billion due to recurring software and structural aircraft defects in the recently delivered 737-MAX variants.
These defects resulted in the prolonged grounding of 45 aircraft and substantial loss of flight operations revenue for the plaintiffs.
Boeing is reviewing the complaint and intends to vigorously defend itself, but warns that an unfavorable ruling could materially affect its cash flows, financial condition, and overall reputation.
        """
    },
    "C": {
        "title": "시나리오 C (예외 - 복잡/난해 공시): 영업권 손상 및 주식보상비용 급증",
        "company": "Legacy Tech Solutions Inc. (LTS)",
        "type": "복잡/난해",
        "raw_disclosure": """
Item 2.02 Results of Operations and Financial Condition.
Legacy Tech Solutions Inc. announced its quarterly financial results.
The company recognized a non-cash goodwill impairment charge of $450 million related to its Enterprise software reporting unit, driven by sustained decreases in projected long-term cash flows.
Additionally, share-based compensation (SBC) expense surged by 120% year-over-year to $180 million due to the accelerated vesting of performance-based restricted stock units (PSUs) granted in 2024.
As a result, the company reported a GAAP net loss of $510 million, despite non-GAAP adjusted EBITDA remaining positive at $45 million.
        """
    }
}
