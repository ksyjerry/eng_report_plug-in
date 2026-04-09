"""계정과목 한→영 사전: 범용. 새 회사 적용 시 확장 가능."""

# 주석 제목
NOTE_TITLE_KO_TO_EN = {
    "일반적 사항": "Corporate information",
    "중요한 회계정책": "Material Accounting Policies",
    "중요한 회계추정 및 가정": "Critical Accounting Estimates and Assumptions",
    "재무위험관리": "Financial risk management",
    "공정가치": "Fair value",
    "영업부문 정보": "Operating segments",
    "범주별 금융상품": "Financial instruments by Categories",
    "현금및현금성자산": "Cash and cash equivalents",
    "금융자산의 신용건전성": "Credit soundness of financial assets",
    "금융자산": "Financial assets",
    "매출채권": "Trade receivables",
    "파생상품": "Derivative financial instruments",
    "기타금융자산 및 기타금융부채": "Other financial assets and liabilities",
    "매입채무 및 기타채무": "Trade and other payables",
    "기타자산 및 기타부채": "Other assets and liabilities",
    "재고자산": "Inventories",
    "유형자산": "Property, plant and equipment",
    "무형자산": "Intangible assets",
    "관계기업투자주식": "Investments in associates",
    "차입금": "Borrowings",
    "리스": "Leases",
    "순확정급여부채": "Net defined benefit liability",
    "기타장기종업원급여부채": "Other long-term employee benefit obligations",
    "법인세비용 및 이연법인세": "Income tax expense and deferred tax",
    "충당부채": "Provisions",
    "자본금과 주식발행초과금": "Issued capital and share premium",
    "주식기준보상": "Share-based payment",
    "자본조정": "Capital adjustments",
    "기타포괄손익누계액": "Accumulated other comprehensive income (loss)",
    "이익잉여금": "Retained earnings (accumulated deficit)",
    "계약자산과 계약부채": "Contract assets and liabilities",
    "영업비용": "Operating expenses",
    "기타수익 및 기타비용": "Other income and expenses",
    "금융수익 및 금융비용": "Finance income and costs",
    "주당손익": "Earnings (loss) per share",
    "영업으로부터 창출된 현금": "Cash flows from operating activities",
    "우발채무 및 약정사항": "Commitments and contingencies",
    "특수관계자 거래": "Transactions with related parties",
    "비지배지분에 대한 정보": "Information on non-controlling interests",
    "매각예정분류": "Classification as held for sale",
    "기타": "Others",
    "보고기간후 사건": "Events after the reporting period",
}

# 재무제표 계정과목
ACCOUNT_KO_TO_EN = {
    # 재무상태표 - 자산
    "자산총계": "Total assets",
    "유동자산": "Current assets",
    "현금및현금성자산": "Cash and cash equivalents",
    "단기금융상품": "Short-term financial instruments",
    "당기손익-공정가치 측정 금융자산": "Financial assets at FVTPL",
    "기타포괄손익-공정가치 측정 금융자산": "Financial assets at FVOCI",
    "매출채권": "Trade account receivables",
    "기타유동금융자산": "Other current financial assets",
    "기타비유동금융자산": "Other non-current financial assets",
    "재고자산": "Inventories",
    "기타유동자산": "Other current assets",
    "기타비유동자산": "Other non-current assets",
    "당기법인세자산": "Current income tax assets",
    "매각예정자산": "Assets held for sale",
    "비유동자산": "Non-current assets",
    "관계기업투자주식": "Investments in associates",
    "유형자산": "Property, plant and equipment",
    "무형자산": "Intangible assets",
    "확정급여자산": "Net defined benefit assets",
    "이연법인세자산": "Deferred income tax assets",

    # 재무상태표 - 부채
    "부채총계": "Total liabilities",
    "유동부채": "Current liabilities",
    "비유동부채": "Non-current liabilities",
    "매입채무": "Trade account payables",
    "차입금": "Borrowings",
    "단기차입금": "Short-term borrowings",
    "장기차입금": "Long-term borrowings",
    "사채": "Debentures",
    "기타유동금융부채": "Other current financial liabilities",
    "기타비유동금융부채": "Other non-current financial liabilities",
    "당기법인세부채": "Income taxes payable",
    "충당부채": "Provisions",
    "순확정급여부채": "Net defined benefit liabilities",
    "이연법인세부채": "Deferred income tax liabilities",
    "리스부채": "Lease liabilities",

    # 재무상태표 - 자본
    "자본총계": "Total equity",
    "자본금": "Issued capital",
    "주식발행초과금": "Capital surplus",
    "자본잉여금": "Capital surplus",
    "자본조정": "Capital adjustments",
    "기타포괄손익누계액": "Accumulated other comprehensive income (loss)",
    "이익잉여금": "Retained earnings",
    "결손금": "Accumulated deficit",
    "비지배지분": "Non-controlling interests",

    # 손익계산서
    "매출액": "Revenue",
    "영업수익": "Revenue",
    "영업비용": "Operating expenses",
    "영업이익": "Operating income",
    "기타수익": "Other income",
    "기타비용": "Other expenses",
    "금융수익": "Finance income",
    "금융비용": "Finance costs",
    "법인세비용": "Income tax expense",
    "당기순이익": "Net income",
    "당기순손실": "Net loss",
    "기본주당순이익": "Basic earnings per share",
    "희석주당순이익": "Diluted earnings per share",

    # 현금흐름표
    "영업활동으로 인한 현금흐름": "Cash flows from operating activities",
    "투자활동으로 인한 현금흐름": "Cash flows from investing activities",
    "재무활동으로 인한 현금흐름": "Cash flows from financing activities",
}


def lookup_en(ko_text):
    """국문 계정과목을 영문으로 변환. 없으면 None."""
    ko_clean = ko_text.strip().replace('  ', ' ')

    # 정확 매칭
    if ko_clean in ACCOUNT_KO_TO_EN:
        return ACCOUNT_KO_TO_EN[ko_clean]
    if ko_clean in NOTE_TITLE_KO_TO_EN:
        return NOTE_TITLE_KO_TO_EN[ko_clean]

    # 부분 매칭
    for ko, en in ACCOUNT_KO_TO_EN.items():
        if ko in ko_clean or ko_clean in ko:
            return en

    return None
