import re


DOMAIN_KEYWORDS = {
    "Criminal": [
        r"\bfir\b",
        r"\bfirst information report\b",
        r"\bbail\b",
        r"\banticipatory bail\b",
        r"\bcognizable\b",
        r"\bnon-bailable\b",
        r"\bchargesheet\b|\bcharge sheet\b",
        r"\baccused\b",
        r"\bcomplainant\b",
        r"\bpolice\b|\bstation house officer\b|\bsho\b",
        r"\bwarrant\b|\barrest\b|\bcustody\b",
        r"\bipc\b|\bbns\b|\bcrpc\b|\bbnss\b|\bsection\s+\d+\s*(?:ipc|bns|crpc|bnss)\b",
    ],
    "Litigation / Civil": [
        r"\bplaint\b",
        r"\bwritten statement\b",
        r"\bsuit\b",
        r"\bplaintiff\b",
        r"\bdefendant\b",
        r"\binjunction\b",
        r"\baffidavit\b",
        r"\bappeal\b",
        r"\bcause of action\b",
        r"\blimitation\b",
        r"\bsummons\b",
        r"\bcourt\b|\bhon'ble\b|\bjudge\b|\bmagistrate\b",
        r"\bcpc\b|\bevidence act\b|\bspecific relief\b|\blegal notice\b",
    ],
    "Corporate / Commercial": [
        r"\bagreement\b",
        r"\bcontract\b",
        r"\bindemnit(y|ication)\b",
        r"\bliability\b",
        r"\barbitration\b",
        r"\bconfidential(ity)?\b|\bnon-disclosure\b|\bnda\b",
        r"\bbreach\b",
        r"\btermination\b",
        r"\bshareholder\b|\bboard resolution\b|\bdirector\b",
        r"\bgoverning law\b|\bjurisdiction\b",
        r"\bservice level\b|\bsla\b|\binvoice\b|\bpayment terms\b",
    ],
    "Property / Family / Labour": [
        r"\bsale deed\b|\bconveyance\b|\btitle deed\b",
        r"\blease\b|\btenancy\b|\blandlord\b|\btenant\b|\brent\b",
        r"\bpower of attorney\b|\bpoa\b",
        r"\bdivorce\b|\bmaintenance\b|\balimony\b|\bcustody of child\b",
        r"\bemployment\b|\btermination of service\b|\bgratuity\b|\bprovident fund\b|\bwages\b",
    ],
}


def classify_domain(text: str) -> dict:
    if not text or not text.strip():
        return {
            "primary_domain": "General / Unclassified",
            "confidence": 0.0,
            "scores": {k: 0 for k in DOMAIN_KEYWORDS},
            "matched_keywords": {k: [] for k in DOMAIN_KEYWORDS},
        }

    scores = {}
    matched = {}

    for domain, patterns in DOMAIN_KEYWORDS.items():
        hits = []
        for pat in patterns:
            found = re.findall(pat, text, flags=re.IGNORECASE)
            if found:
                hits.extend([m if isinstance(m, str) else " ".join(m) for m in found])
        scores[domain] = len(hits)
        matched[domain] = sorted(set(h.strip() for h in hits if h.strip()))[:15]

    best_domain, best_score = max(scores.items(), key=lambda x: x[1])
    total_hits = sum(scores.values())

    if best_score == 0 or total_hits == 0:
        primary_domain = "General / Unclassified"
        confidence = 0.0
    else:
        primary_domain = best_domain
        confidence = round(min(100.0, (best_score / max(total_hits, 1)) * 100.0), 1)

    return {
        "primary_domain": primary_domain,
        "confidence": confidence,
        "scores": scores,
        "matched_keywords": matched,
    }


def extract_key_details(text: str) -> dict:
    dates = sorted(set(re.findall(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|"
        r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b",
        text,
        flags=re.IGNORECASE,
    )))

    amounts = sorted(set(re.findall(
        r"(?:₹|\$|INR|USD|Rs\.?)\s?\d[\d,]*(?:\.\d{1,2})?(?:\s?(?:lakh|crore|million|billion|k))?",
        text,
        flags=re.IGNORECASE,
    )))

    sections = sorted(set(re.findall(
        r"\b(?:Section|Sec\.?|Article|Order|Rule)\s+\d+[A-Za-z0-9\-]*(?:\s*\([A-Za-z0-9]+\))?(?:\s+(?:of\s+)?(?:IPC|BNS|CrPC|BNSS|CPC|NI Act|Contract Act))?\b",
        text,
        flags=re.IGNORECASE,
    )))

    ref_numbers = sorted(set(re.findall(
        r"\b(?:FIR\s*(?:No\.?|#)?\s*[:\-]?\s*[A-Za-z0-9/\-]+|Case\s*(?:No\.?|#)?\s*[:\-]?\s*[A-Za-z0-9/\-]+|Ref\.?\s*(?:No\.?|#)?\s*[:\-]?\s*[A-Za-z0-9/\-]+)\b",
        text,
        flags=re.IGNORECASE,
    )))

    return {
        "dates": dates[:20],
        "amounts": amounts[:20],
        "sections": sections[:25],
        "ref_numbers": ref_numbers[:15],
    }