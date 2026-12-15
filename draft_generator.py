from datetime import date


def generate_legal_draft(
    draft_type: str,
    party_one: str = "[Party 1 / Applicant / Client Name]",
    party_two: str = "[Party 2 / Opposite Party / Respondent Name]",
    ref_no: str = "[Case / FIR / Notice / Agreement Ref No.]",
    date_ref: str = "[Date of Document / Incident]",
    facts_or_points: str = "[Key facts, clauses, or relief points]",
    domain: str = "General / Unclassified",
) -> str:
    today_str = date.today().strftime("%d-%m-%Y")
    p1 = party_one.strip() or "[Party 1 / Applicant / Client Name]"
    p2 = party_two.strip() or "[Party 2 / Opposite Party / Respondent Name]"
    ref = ref_no.strip() or "[Ref / Case / Notice No.]"
    dt = date_ref.strip() or "[Date]"
    pts = facts_or_points.strip() or "[Enter specific facts, clause references, or requested relief]"

    if draft_type == "Reply to Legal Notice":
        return f"""WITHOUT PREJUDICE

Date: {today_str}
Reference No.: {ref}

To,
{p2}

Subject: Reply to Notice / Communication dated {dt} (Ref: {ref})

Dear Sir/Madam,

Under instructions from and on behalf of {p1}, this is a preliminary/formal response to your communication/notice dated {dt} bearing reference {ref}.

1. {p1} denies all allegations, assertions, or claims made in the said communication that are contrary to record, law, or facts, save and except those specifically admitted herein.
2. Key facts and position of {p1}:
   {pts}
3. {p1} reserves all legal rights, contentions, counter-claims, and remedies available under applicable law. Nothing herein shall be construed as a waiver of any right or defense.

Sincerely,

For / On behalf of {p1}
(Authorized Signatory / Counsel)
"""

    if draft_type == "Bail / Police Notice Response (Criminal)":
        return f"""IN THE MATTER OF:
Reference / FIR / Notice No.: {ref}
Date of Reference: {dt}
Party / Applicant: {p1}
Concerned Authority / Complainant: {p2}

APPLICATION / FORMAL STATEMENT

Date: {today_str}

1. The applicant/undersigned ({p1}) is a law-abiding person and is ready to cooperate with lawful inquiry/proceedings in accordance with law.
2. Relevant facts and submissions regarding {ref} (dated {dt}):
   {pts}
3. {p1} undertakes to appear as and when lawfully required, not to tamper with evidence or influence witnesses, and to abide by reasonable conditions imposed by the competent authority or Hon'ble Court.

PRAYER:
In view of the above facts and circumstances, it is most respectfully prayed that appropriate relief / protection / consideration be granted in the interest of justice.

Submitted by:
{p1}
(Through Counsel, if applicable)
"""

    if draft_type == "Contract Breach / Termination / Counter-Draft":
        return f"""FORMAL NOTICE / CONTRACTUAL RESPONSE

Date: {today_str}
Agreement / Reference: {ref} (Dated: {dt})
From: {p1}
To: {p2}

Subject: Notice / Response under Reference {ref} ({domain})

Dear {p2},

This is with reference to the arrangement/agreement/communication bearing reference {ref} dated {dt}.

1. Observations / Clauses / Facts in Issue:
   {pts}
2. Requested Action / Cure / Resolution:
   {p1} requests {p2} to review the above points and provide a written response or take corrective action within the stipulated / reasonable timeframe under the agreement and applicable law.
3. All rights, claims for damages/remedies, and contractual protections of {p1} remain expressly reserved.

Sincerely,

For {p1}
Authorized Signatory
"""

    return f"""LEGAL DRAFT / SUBMISSION NOTE

Date: {today_str}
Domain: {domain}
Reference No.: {ref} (Date: {dt})
First Party / Sender: {p1}
Second Party / Recipient: {p2}

Summary of Facts & Points:
{pts}

Proposed Action / Relief / Terms:
- Verify all dates, statutory provisions, and documentary annexures before final filing or dispatch.
- Review obligations, timelines, and legal consequences with a qualified legal practitioner.

Prepared by:
{p1}
"""