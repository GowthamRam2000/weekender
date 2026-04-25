"""Clause chunker with semantic boundary detection tuned for Indian legal documents."""

import hashlib
import re
from typing import Any

import structlog

from src.config import get_settings
from src.models import Clause

logger = structlog.get_logger()

# Common clause heading patterns
CLAUSE_HEADINGS = [
    r"^(?:\d+\.[\d\.]*\s+)?(?:Article|Section|Clause|\d+\.)\s+(.+)",
    r"^([A-Z][A-Z\s\-]{3,50})$",  # ALL CAPS headings
    r"^(\d+\.\s+[A-Z][A-Za-z\s]+)$",  # Numbered headings
    r"^(Schedule|Annexure|Appendix)\s*[A-Z\d]*\s*[-:]?\s*(.*)",  # Schedules and Annexures
]

# Heuristic clause type detection — expanded for Indian law
CLAUSE_TYPES = {
    # Standard types
    "termination": ["termination", "terminate", "expiration", "expiry", "cancellation", "rescission", "void", "null and void"],
    "liability": ["liability", "limitation of liability", "damages", "indemnif", "cap", "limitation", "exclusion", "consequential loss", "liquidated damages"],
    "ip": ["intellectual property", "ip", "ownership", "license", "work for hire", "work made for hire", "patent", "trademark", "copyright", "design", "proprietary"],
    "privacy": ["privacy", "data protection", "gdpr", "personal data", "pii", "confidential", "dpa", "dpdp", "information technology"],
    "payment": ["payment", "fee", "pricing", "invoice", "billing", "subscription", "consideration", "stamp duty", "registration charges"],
    "warranty": ["warranty", "warranties", "disclaimer", "as is", "representation", "covenant"],
    "governing_law": ["governing law", "jurisdiction", "venue", "dispute resolution", "arbitration", "mediation", "conciliation", "lok adalat", "seat", "tribunal"],
    "force_majeure": ["force majeure", "act of god", "unforeseeable", "beyond control", "epidemic", "pandemic", "lockdown"],
    "assignment": ["assignment", "assign", "transfer", "subcontract", "novation"],
    "auto_renewal": ["renewal", "auto-renew", "automatic renewal", "evergreen", "extension"],
    "sla": ["sla", "service level", "uptime", "availability", "downtime", "penalty"],
    "audit": ["audit", "inspection", "examination", "due diligence", "statutory audit"],
    "insurance": ["insurance", "coverage", "policy", "claim", "risk coverage"],
    "mfn": ["most favored", "mfn", "best price", "preferential"],
    "non_compete": ["non-compete", "non-competition", "exclusivity", "exclusive", "restraint of trade"],

    # Indian-specific types
    "stamp_duty": [
        "stamp duty", "stamp act", "e-stamp", "franking", "stamp paper", "revenue stamp", "adjudication",
        # Hindi
        "मुद्रांक शुल्क", "मुद्रांक अधिनियम", "मुद्रांक कागज",
        # Tamil
        "முத்திரை கடமை", "முத்திரை சட்டம்", "முத்திரை காகிதம்",
        # Telugu
        "స్టాంప్ డ్యూటీ", "స్టాంప్ చట్టం", "స్టాంప్ పేపర్",
        # Bengali
        "স্ট্যাম্প ডিউটি", "স্ট্যাম্প আইন", "স্ট্যাম্প কাগজ",
    ],
    "registration": [
        "registration", "sub-registrar", "registered document", "registration act", " compulsorily registrable",
        # Hindi
        "पंजीकरण", "पंजीयक", "पंजीकृत दस्तावेज़", "पंजीकरण अधिनियम",
        # Tamil
        "பதிவு", "பதிவாளர்", "பதிவு செய்யப்பட்ட",
        # Telugu
        "రిజిస్ట్రేషన్", "సబ్-రిజిస్ట్రార్", "రిజిస్టర్డ్",
        # Bengali
        "নিবন্ধন", "সাব-রেজিস্ট্রার", "নিবন্ধিত",
    ],
    "rera": [
        "rera", "real estate regulation", "maha rera", "up rera", "project registration", "qpr", "occupancy certificate", "completion certificate",
        # Hindi
        "रेरा", "रियल एस्टेट नियमन", "परियोजना पंजीकरण", "अधिभोग प्रमाण पत्र",
        # Tamil
        "ரேரா", "நிலம் மற்றும் கட்டிட விதி", "திட்ட பதிவு", "குடியிருப்பு சான்றிதழ்",
        # Telugu
        "రెరా", "రియల్ ఎస్టేట్ నియంత్రణ", "ప్రాజెక్ట్ రిజిస్ట్రేషన్", "నివాస ప్రమాణ పత్రం",
        # Bengali
        "রেরা", "রিয়েল এস্টেট নিয়ন্ত্রণ", "প্রকল্প নিবন্ধন", "বসবাস প্রমাণপত্র",
    ],
    "fema": ["fema", "foreign exchange", "outward remittance", "inward remittance", "authorised dealer", "ad code", "rbi approval"],
    "tax": [
        "gst", "goods and services tax", "income tax", "tds", "withholding tax", "tax deduction", "input tax credit", "itc", "sgst", "cgst", "igst",
        # Hindi
        "जीएसटी", "वस्तु और सेवा कर", "आयकर", "कर कटौती",
        # Tamil
        "ஜிஎஸ்டி", "பொருட்கள் மற்றும் சேவை வரி", "வருமான வரி",
        # Telugu
        "జీఎస్టీ", "వస్తువులు మరియు సేవల పన్ను", "ఆదాయ పన్ను",
        # Bengali
        "জিএসটি", "পণ্য ও সেবা কর", "আয়কর",
    ],
    "pf_esi": [
        "provident fund", "epf", "employees provident", "esi", "employee state insurance", "gratuity", "bonus", "minimum wages",
        # Hindi
        "भविष्य निधि", "कर्मचारी भविष्य निधि", "कर्मचारी राज्य बीमा", "बोनस",
        # Tamil
        "பிஎஃப்", "ஊழியர்கள் வருங்கால நிதி", "ஊழியர் மாநில காப்பீடு", "போனஸ்",
        # Telugu
        "పిఎఫ్", "ఉద్యోగి భవిష్యత్ నిధి", "ఉద్యోగి రాష్ట్ర బీమా", "బోనస్",
        # Bengali
        "পিএফ", "কর্মচারী ভবিষ্যৎ নিধি", "কর্মচারী রাজ্য বীমা", "বোনাস",
    ],
    "roc_compliance": ["roc", "registrar of companies", "mca", "ministry of corporate affairs", "form filing", "annual return", "balance sheet"],
    "sebi": ["sebi", "securities and exchange board", "listing agreement", "takeover code", "insider trading", "delisting"],
    "environment": ["environment", "pollution control", "clearance", "ec", "environmental impact", "moef", "cpcb", "spcb"],
    "labour": [
        "labour", "industrial dispute", "factory act", "shops and establishments", "contract labour", "maternity benefit", "sexual harassment", "posh",
        # Hindi
        "श्रम", "औद्योगिक विवाद", "कारखाना अधिनियम", "अनुबंध श्रम",
        # Tamil
        "தொழிலாளர்", "தொழிற்சங்க", "ஆலை சட்டம்", "ஒப்பந்தத் தொழிலாளர்",
        # Telugu
        "కార్మిక", "పారిశ్రామిక వివాదం", "కర్మాగార చట్టం", "ఒప్పంద కార్మిక",
        # Bengali
        "শ্রমিক", "শিল্প বিবাদ", "কারখানা আইন", "চুক্তি শ্রমিক",
    ],
    "posh": [
        "sexual harassment", "posh", "prevention of sexual harassment", "internal complaints committee", "icc", "vishaka",
        # Hindi
        "यौन उत्पीड़न", "यौन उत्पीड़न की रोकथाम", "आंतरिक शिकायत समिति",
        # Tamil
        "பாலியல் துன்புறுத்தல்", "பாலியல் துன்புறுத்தலைத் தடுப்பது", "உள்ளக புகார் குழு",
        # Telugu
        "లైంగిక వేధింపులు", "లైంగిక వేధింపుల నిరోధకం", "అంతర్గత ఫిర్యాదు కమిటీ",
        # Bengali
        "যৌন হয়রানি", "যৌন হয়রানি প্রতিরোধ", "অভ্যন্তরীণ অভিযোগ কমিটি",
    ],
}

# Specificity priority for tie-breaking: higher number = more specific, wins ties
CLAUSE_TYPE_PRIORITY = {
    "rera": 10,
    "posh": 10,
    "sebi": 9,
    "fema": 9,
    "roc_compliance": 9,
    "pf_esi": 8,
    "tax": 8,
    "stamp_duty": 8,
    "registration": 7,
    "environment": 7,
    "labour": 7,
    "force_majeure": 6,
    "non_compete": 6,
    "auto_renewal": 6,
    "mfn": 6,
    "sla": 5,
    "audit": 5,
    "insurance": 5,
    "governing_law": 5,
    "ip": 5,
    "privacy": 5,
    "payment": 4,
    "liability": 4,
    "warranty": 4,
    "assignment": 4,
    "termination": 3,
}


class ClauseChunker:
    """Split document text into semantic clauses."""

    def __init__(self) -> None:
        self.heading_patterns = [re.compile(p, re.IGNORECASE) for p in CLAUSE_HEADINGS]

    def chunk(self, markdown_text: str) -> list[Clause]:
        """Split markdown text into clauses.

        Strategy:
        1. Split by double newlines and headings
        2. Merge short paragraphs under the same heading
        3. Tag each chunk with inferred clause type
        """
        if not markdown_text.strip():
            return []

        # Normalize line endings
        text = markdown_text.replace("\r\n", "\n")

        # Split on likely clause boundaries
        raw_chunks = self._split_on_boundaries(text)

        clauses: list[Clause] = []
        current_heading = ""
        page = 1

        for idx, chunk in enumerate(raw_chunks):
            chunk = chunk.strip()
            if not chunk or len(chunk) < 20:
                continue

            heading = self._extract_heading(chunk)
            if heading:
                current_heading = heading
                # Remove heading from chunk text
                chunk = re.sub(r"^#{1,6}\s*", "", chunk)
                chunk = re.sub(r"^\d+\.[\d\.]*\s*", "", chunk)

            clause_type = self._detect_clause_type(current_heading, chunk)

            clause = Clause(
                id=f"c{idx:03d}",
                text=chunk,
                heading=current_heading or None,
                page=page,
                clause_type=clause_type,
            )
            clauses.append(clause)

        logger.info("chunker.complete", clauses=len(clauses))
        return clauses

    def _split_on_boundaries(self, text: str) -> list[str]:
        """Split text on clause boundaries."""
        # Split on markdown headings and double newlines
        parts = re.split(r"\n(?=#{1,6}\s|\d+\.[\d\.]*\s+[A-Z])", text)
        # Also split on double newlines for long sections
        result: list[str] = []
        for part in parts:
            if len(part) > 2000:
                subparts = part.split("\n\n")
                result.extend(subparts)
            else:
                result.append(part)
        return result

    def _extract_heading(self, text: str) -> str:
        """Extract heading from chunk if present."""
        lines = text.split("\n")
        first_line = lines[0].strip()

        # Markdown heading
        if first_line.startswith("#"):
            return first_line.lstrip("#").strip()

        # Numbered heading
        for pattern in self.heading_patterns:
            match = pattern.match(first_line)
            if match:
                return match.group(1).strip() if match.group(1) else match.group(2).strip() if match.lastindex and match.lastindex > 1 else first_line

        return ""

    def _detect_clause_type(self, heading: str, text: str) -> str | None:
        """Detect clause type from heading and content.

        Uses specificity-based tie-breaking: if multiple types score equally,
        the more specific type wins (e.g., rera > registration, posh > labour).
        """
        combined = (heading + " " + text[:500]).lower()
        scores: dict[str, int] = {}
        for ctype, keywords in CLAUSE_TYPES.items():
            score = sum(1 for kw in keywords if kw in combined)
            if score > 0:
                scores[ctype] = score

        if not scores:
            return None

        # Tie-breaking: prefer more specific types when scores are equal
        max_score = max(scores.values())
        candidates = [c for c, s in scores.items() if s == max_score]
        if len(candidates) == 1:
            return candidates[0]

        # Multiple candidates with same score — pick highest priority
        return max(
            candidates,
            key=lambda c: CLAUSE_TYPE_PRIORITY.get(c, 0),
        )

    def hash_clause(self, clause: Clause) -> str:
        """Generate hash for clause caching."""
        return hashlib.sha256(clause.text.encode("utf-8")).hexdigest()[:16]
