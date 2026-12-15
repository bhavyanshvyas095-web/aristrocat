import re


CONSEQUENCE_RULES = [
    {
        "category": "Criminal / Police / Warrant",
        "risk": "High",
        "pattern": r"\b(?:arrest|warrant|non-bailable|custody|fir|chargesheet|charge sheet|abscond)\b",
        "consequence": "Arrest, police custody, court warrant execution, ya bail opposition ka khatra ho sakta hai.",
        "action": "Turant criminal advocate se consult karein, appearance/bail timeline check karein, aur kisi bhi statement se pehle legal advice lein.",
    },
    {
        "category": "Court Summons / Ex-Parte Risk",
        "risk": "High",
        "pattern": r"\b(?:summons|ex-parte|default judgment|contempt|injunction|show cause)\b",
        "consequence": "Nirdharit date par haazir na hone ya reply na dene par ex-parte order, adverse decree, ya contempt proceedings ho sakti hain.",
        "action": "Hearing/reply date aur court/authority details verify karein aur samay par vakalatnama/reply/written statement file karein.",
    },
    {
        "category": "Financial Liability / Penalty / Damages",
        "risk": "High",
        "pattern": r"\b(?:unlimited liability|penalty|liquidated damages|fine|forfeiture|attachment|compensation|damages)\b",
        "consequence": "Bhari financial loss, security deposit forfeiture, penalty payment, ya asset/account attachment ka risk ho sakta hai.",
        "action": "Exact amount, cap/limit, aur trigger conditions padhein; financial exposure ka calculation karke negotiate ya dispute karein.",
    },
    {
        "category": "One-Sided / Unilateral Rights",
        "risk": "High",
        "pattern": r"\b(?:sole discretion|without notice|unilateral|irrevocable|perpetual|waive(?:s|d)?\s+(?:all\s+)?rights?)\b",
        "consequence": "Ek paksh ko bina notice ya reason ke action lene ka haq mil sakta hai aur aapke legal rights ya remedies limit ho sakte hain.",
        "action": "In terms ko strike through / modify karwayein ya clear notice aur mutual consent ki condition add karwayein.",
    },
    {
        "category": "Termination / Breach / Lock-in",
        "risk": "Medium",
        "pattern": r"\b(?:breach|terminat(?:e|ion)|lock-?in|non-compete|exclusivity|default)\b",
        "consequence": "Contract turant terminate ho sakta hai, lock-in fee lag sakti hai, ya business/employment restrictions apply ho sakti hain.",
        "action": "Cure period (breach sudharne ka time), notice period, aur post-termination restrictions dhyan se check karein.",
    },
    {
        "category": "Dispute Resolution / Jurisdiction",
        "risk": "Medium",
        "pattern": r"\b(?:arbitration|jurisdiction|governing law|seat of arbitration|court at)\b",
        "consequence": "Dispute hone par kisi door ke city/court ya arbitration forum mein jaana pad sakta hai, jisse cost aur time badh sakta hai.",
        "action": "Governing law, venue/jurisdiction, aur arbitration cost/rules check karein.",
    },
    {
        "category": "Confidentiality / IP / Notice",
        "risk": "Low",
        "pattern": r"\b(?:confidential(?:ity)?|non-disclosure|intellectual property|copyright|patent|trademark|notice period)\b",
        "consequence": "Information leak ya IP misuse par injunction/damages claim aa sakta hai, ya notice miss hone par rights affect ho sakte hain.",
        "action": "Confidentiality ki duration, exceptions, IP ownership, aur formal notice delivery mode (email/registered post) verify karein.",
    },
]


def split_into_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", cleaned)
    return [p.strip() for p in parts if len(p.strip()) > 15]


def extract_deadlines(text: str) -> list[str]:
    if not text:
        return []
    matches = re.findall(
        r"\b(?:within|not later than|prior to|at least)\s+\d+\s+(?:days?|weeks?|months?|years?|hours?)\b[^.!?\n]*",
        text,
        flags=re.IGNORECASE,
    )
    return [re.sub(r"\s+", " ", m).strip() for m in matches][:15]


def analyze_consequences(text: str, domain: str = "General / Unclassified") -> dict:
    sentences = split_into_sentences(text)
    findings = []

    for rule in CONSEQUENCE_RULES:
        regex = re.compile(rule["pattern"], flags=re.IGNORECASE)
        matched_clauses = []
        for sent in sentences:
            if regex.search(sent):
                matched_clauses.append(sent)

        if matched_clauses:
            findings.append({
                "category": rule["category"],
                "risk": rule["risk"],
                "consequence": rule["consequence"],
                "action": rule["action"],
                "clauses": list(dict.fromkeys(matched_clauses))[:5],
            })

    risk_weights = {"High": 3, "Medium": 2, "Low": 1}
    raw_score = sum(risk_weights.get(item["risk"], 1) * len(item["clauses"]) for item in findings)
    risk_score = min(100, raw_score * 8)

    if risk_score >= 65:
        overall_level = "High Risk"
    elif risk_score >= 30:
        overall_level = "Medium Risk"
    else:
        overall_level = "Low Risk"

    deadlines = extract_deadlines(text)

    return {
        "domain": domain,
        "overall_level": overall_level,
        "risk_score": risk_score,
        "findings": findings,
        "deadlines": deadlines,
        "disclaimer": (
            "Yeh tool 100% offline rule-based analysis deta hai aur kisi lawyer ya "
            "formal legal advice ka replacement nahi hai."
        ),
    }