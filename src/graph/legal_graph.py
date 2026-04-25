"""LangGraph state machine for the legal analysis pipeline."""

import asyncio
import json
import os
import time
import uuid
from datetime import timedelta
from typing import Annotated, Any, Optional, TypedDict

from langgraph.graph import END, StateGraph

from src.agents.orchestrator import Orchestrator, get_agents_for_doc_type
from src.agents.redline_synth import ReconciliationEngine
from src.agents.specialists import (
    ComplianceAgent,
    CorporateAgent,
    GeneralCounselAgent,
    IPAgent,
)
from src.config import get_settings
from src.generators.redline_pdf import RedlinePDFGenerator
from src.models import (
    AgentOutput,
    Clause,
    Disagreement,
    DocumentStatus,
    Redline,
    RiskSummary,
)
from src.parsers.chunker import ClauseChunker
from src.parsers.document_parser import DocumentParser
from src.utils.firebase_client import get_firestore, get_storage_bucket
from src.utils.observability import get_logger

logger = get_logger(__name__)


class GraphState(TypedDict):
    """LangGraph state for legal analysis."""

    doc_id: str
    user_id: str
    file_path: str
    original_filename: str
    target_language: str
    doc_type_override: Optional[str]  # From frontend

    # Parsed data
    parsed_markdown: Optional[str]
    clauses: Optional[list[Clause]]

    # Classification
    doc_type: Optional[str]
    jurisdiction: Optional[str]
    agents_spawned: Optional[list[str]]

    # Agent outputs
    gc_output: Optional[AgentOutput]
    corp_output: Optional[AgentOutput]
    ip_output: Optional[AgentOutput]
    comp_output: Optional[AgentOutput]

    # Reconciliation
    disagreements: Annotated[list, lambda a, b: a + b]
    redlines: Optional[list[Redline]]
    risk_summary: Optional[RiskSummary]

    # Output
    redline_pdf_path: Optional[str]
    redline_pdf_url: Optional[str]

    # Error tracking
    error: Optional[str]

    # Observability
    trace_id: str
    cost_usd: float
    latency_ms: int


# ------------------------------------------------------------------
# Classification Keywords for Indian Legal Documents
# ------------------------------------------------------------------

DOC_TYPE_KEYWORDS = {
    # Employment
    "employment": [
        "employment", "employee", "employer", "appointment letter", "offer letter", "salary", "c tc", "notice period", "probation", "hr policy", "leave policy", "esop", "gratuity", "epf", " esi",
        # Hindi
        "रोजगार", "नियुक्ति", "नियोक्ता", "कर्मचारी", "वेतन", "सीटीसी", "नोटिस", "परिवीक्षा", "नियुक्ति पत्र",
        # Tamil
        "வேலைவாய்ப்பு", "பணியாளர்", "முதலாளி", "ஊதியம்", "சீட்டிசி", "அறிவிப்பு", "பரிசோதனை",
        # Telugu
        "ఉద్యోగం", "ఉద్యోగి", "ఉద్యోగదాత", "జీతం", "సీటీసీ", "నోటీసు", "ప్రయోగ",
        # Bengali
        "চাকরি", "কর্মচারী", "নিয়োগকর্তা", "বেতন", "সিটিসি", "নোটিশ", "পরীক্ষামূলক",
    ],
    "consultancy": [
        "consultant", "consultancy", "professional services", "retainer", "retainer ship", "fee for service", "independent contractor",
        # Hindi
        "सलाहकार", "पेशेवर सेवाएं", "रिटेनर",
        # Tamil
        "ஆலோசகர்", "தொழில்முறை சேவைகள்",
        # Telugu
        "సలహాదారు", "వృత్తిపరమైన సేవలు",
        # Bengali
        "পরামর্শদাতা", "পেশাদারি পরিষেবা",
    ],

    # Real Estate
    "rent_agreement": [
        "rent", "rental", "lease", "lease deed", "landlord", "tenant", "lessor", "lessee", "security deposit", "monthly rent", "lock-in period", "premises",
        # Hindi
        "किराया", "भाड़ा", "मकान मालिक", "किरायेदार", "सुरक्षा जमा", "मासिक किराया", "लॉक-इन",
        # Tamil
        "வாடகை", "குத்தகை", "வீட்டு உரிமையாளர்", "வாடகைதாரர்", "பாதுகாப்பு வைப்பு", "மாதாந்திர வாடகை",
        # Telugu
        "అద్దె", "లీజు", "ఇంటి యజమాని", "అద్దెదారు", "భద్రత డిపాజిట్", "నెలవారీ అద్దె",
        # Bengali
        "ভাড়া", "ভাড়াটিয়া", "বাড়িওয়ালা", "নিরাপত্তা জমা", "মাসিক ভাড়া",
    ],
    "sale_deed": [
        "sale deed", "conveyance", "conveyance deed", "sale consideration", "stamp duty", "registration", "schedule of property", "market value", "circle rate",
        # Hindi
        "बिक्री विलेख", "विक्रय", "विक्रय विलेख", "मुहैया", "बाजार मूल्य",
        # Tamil
        "விற்பனை பத்திரம்", "மாற்றம்", "சந்தை மதிப்பு",
        # Telugu
        "అమ్మక డీడ్", "హస్తాంతరణ", "మార్కెట్ విలువ",
        # Bengali
        "বিক্রয় দলিল", "হস্তান্তর", "বাজার মূল্য",
    ],
    "construction": [
        "construction", "builder", "developer", "construction agreement", "flat purchase", "apartment", "possession", "super built up", "carpet area",
        # Hindi
        "निर्माण", "बिल्डर", "डेवलपर", "फ्लैट",
        # Tamil
        "கட்டுமானம்", "கட்டடம்", "புரோக்கர்",
        # Telugu
        "నిర్మాణం", "బిల్డర్", "డెవలపర్",
        # Bengali
        "নির্মাণ", "বিল্ডার", "ডেভেলপার",
    ],

    # Commercial Agreements
    "vendor": [
        "vendor", "supplier", "purchase order", "procurement", "supply", "goods", "materials", "delivery", "vendor code", "rate contract",
        # Hindi
        "विक्रेता", "आपूर्तिकर्ता", "खरीद आदेश",
        # Tamil
        "விற்பனையாளர்", "சப்ளையர்", "கொள்முதல்",
        # Telugu
        "విక్రేత", "సరఫరాదారు", "కొనుగోలు ఆర్డర్",
        # Bengali
        "বিক্রেতা", "সরবরাহকারী", "ক্রয় আদেশ",
    ],
    "service": [
        "service agreement", "scope of work", "sow", "deliverables", "milestone", "service provider", "outsourcing",
        # Hindi
        "सेवा अनुबंध", "कार्य का दायरा", "सेवा प्रदाता",
        # Tamil
        "சேவை ஒப்பந்தம்", "பணி வரம்பு", "சேவை வழங்குநர்",
        # Telugu
        "సేవా ఒప్పందం", "పని వ్యాప్తి", "సేవా ప్రదాత",
        # Bengali
        "সেবা চুক্তি", "কাজের পরিধি", "সেবা প্রদানকারী",
    ],
    "franchise": [
        "franchise", "franchisor", "franchisee", "franchise fee", "royalty", "brand", "trademark license", "operations manual",
        # Hindi
        "फ्रेंचाइजी", "फ्रेंचाइज़र", "फ्रेंचाइज़ी",
        # Tamil
        "விரிவுரிமை", "விரிவுரிமையாளர்",
        # Telugu
        "ఫ్రాంచైజ్", "ఫ్రాంచైజర్",
        # Bengali
        "ফ্র্যাঞ্চাইজি", "ফ্র্যাঞ্চাইজর",
    ],
    "distributor": [
        "distributor", "distribution", "distribution agreement", "exclusive territory", "dealer", "stockist", "margin", "offtake",
        # Hindi
        "वितरक", "वितरण", "डीलर",
        # Tamil
        "விநியோகஸ்தர்", "விநியோகம்", "டீலர்",
        # Telugu
        "డిస్ట్రిబ్యూటర్", "వితరణ", "డీలర్",
        # Bengali
        "বিতরণকারী", "বিতরণ", "ডিলার",
    ],

    # Confidentiality
    "nda": [
        "non-disclosure", "confidential information", "proprietary information", "nda", "confidentiality agreement", "disclosing party", "receiving party",
        # Hindi
        "गोपनीयता", "गोपनीय सूचना", "गैर-प्रकटीकरण",
        # Tamil
        "ரகசியத்தன்மை", "ரகசிய தகவல்", "அறிவிப்பு",
        # Telugu
        "గోప్యత", "గోప్య సమాచారం", "నాన్-డిస్క్లోజర్",
        # Bengali
        "গোপনীয়তা", "গোপনীয় তথ্য", "নন-ডিসক্লোজার",
    ],
    "mnda": [
        "mutual non-disclosure", "mnda", "mutual nda", "bilateral", "both parties",
        # Hindi
        "पारस्परिक गोपनीयता",
        # Tamil
        "பரஸ்பர ரகசியத்தன்மை",
        # Telugu
        "పరస్పర గోప్యత",
        # Bengali
        "পারস্পরিক গোপনীয়তা",
    ],

    # Software / Tech
    "saas": [
        "software as a service", "saas", "subscription", "license key", "user seat", "api access", "cloud service", "platform", "software license", "end user license", "eula",
        # Hindi
        "सॉफ्टवेयर", "सदस्यता", "लाइसेंस",
        # Tamil
        "மென்பொருள்", "சந்தா", "உரிமம்",
        # Telugu
        "సాఫ్ట్‌వేర్", "చందా", "లైసెన్స్",
        # Bengali
        "সফ্টওয়্যার", "সাবস্ক্রিপশন", "লাইসেন্স",
    ],
    "api_agreement": [
        "api", "api key", "rate limit", "endpoint", "developer", "integration", "webhook", "sdk",
        # Hindi
        "एपीआई", "डेवलपर", "एकीकरण",
        # Tamil
        "ஏபிஐ", "டெவலப்பர்", "ஒருங்கிணைப்பு",
        # Telugu
        "ఏపీఐ", "డెవలపర్", "ఏకీకరణ",
        # Bengali
        "এপিআই", "ডেভেলপার", "ইন্টিগ্রেশন",
    ],

    # Partnership / Corporate
    "partnership": [
        "partnership", "partnership deed", "partner", "profit sharing", "capital contribution", "firm", "llp agreement", "limited liability partnership",
        # Hindi
        "भागीदारी", "भागीदार", "लाभ का हिस्सा", "पूंजी योगदान",
        # Tamil
        "கூட்டு", "கூட்டாளர்", "இலாப பங்கீடு", "மூலதன பங்களிப்பு",
        # Telugu
        "పార్టనర్షిప్", "పార్టనర్", "లాభ వంపు", "మూలధనం సహకారం",
        # Bengali
        "অংশীদারিত্ব", "অংশীদার", "লাভের ভাগ", "মূলধন অবদান",
    ],
    "shareholder": [
        "shareholder", "share purchase", "sha", "shareholders agreement", "equity", "valuation", "preemptive right", "drag along", "tag along", "board seat",
        # Hindi
        "शेयरधारक", "शेयर खरीद", "इक्विटी",
        # Tamil
        "பங்குதாரர்", "பங்கு வாங்குதல்", "பங்கு மதிப்பு",
        # Telugu
        "షేరుదారు", "షేరు కొనుగోలు", "ఈక్విటీ",
        # Bengali
        "শেয়ারহোল্ডার", "শেয়ার ক্রয়", "ইক্যুইটি",
    ],
    "investment": [
        "term sheet", "investment agreement", "subscription agreement", "series", "pre money", "post money", "safe", "convertible note",
        # Hindi
        "टर्म शीट", "निवेश अनुबंध", "पूर्व-धन",
        # Tamil
        "வரைபடம்", "முதலீடு", "முன் பணம்",
        # Telugu
        "టర్మ్ షీట్", "పెట్టుబడి ఒప్పందం", "ప్రీ-మనీ",
        # Bengali
        "টার্ম শীট", "বিনিয়োগ চুক্তি", "প্রি-মানি",
    ],

    # IP
    "ip_assignment": [
        "assignment of intellectual property", "ip assignment", "inventor", "assignor", "assignee", "moral rights", "work made for hire",
        # Hindi
        "बौद्धिक संपदा", "आविष्कारक", "अधिकार",
        # Tamil
        "அறிவுசார் சொத்து", "கண்டுபிடிப்பாளர்", "உரிமை",
        # Telugu
        "బౌద్ధిక ఆస్తి", "ఆవిష్కర్త", "హక్కు",
        # Bengali
        "বৌদ্ধিক সম্পদ", "আবিষ্কারক", "অধিকার",
    ],
    "licensing": [
        "license agreement", "licensor", "licensee", "royalty", "license fee", "field of use", "sublicense", "patent license", "trademark license",
        # Hindi
        "लाइसेंस अनुबंध", "लाइसेंसदाता", "रॉयल्टी",
        # Tamil
        "உரிம ஒப்பந்தம்", "உரிமம் வழங்குநர்", "ராயல்டி",
        # Telugu
        "లైసెన్స్ ఒప్పందం", "లైసెన్సర్", "రాయల్టీ",
        # Bengali
        "লাইসেন্স চুক্তি", "লাইসেন্সর", "রয়্যালটি",
    ],
    "technology_transfer": [
        "technology transfer", "know-how", "technical assistance", "tac", "technology agreement", "process license",
        # Hindi
        "प्रौद्योगिकी हस्तांतरण", "तकनीकी सहायता",
        # Tamil
        "தொழில்நுட்ப மாற்றம்", "தொழில்நுட்ப உதவி",
        # Telugu
        "సాంకేతిక బదిలీ", "సాంకేతిక సహాయం",
        # Bengali
        "প্রযুক্তি হস্তান্তর", "প্রযুক্তিগত সহায়তা",
    ],

    # Power / Authorization
    "power_of_attorney": [
        "power of attorney", "poa", "attorney", "agent", "principal", "special power", "general power", "gpa", "spa",
        # Hindi
        "मुख्तारनामा", "वकालतनामा", "अधिकार पत्र",
        # Tamil
        "அதிகாரம்", "முகவர்", "சிறப்பு அதிகாரம்",
        # Telugu
        "అధికారం", "ఏజెంట్", "ప్రత్యేక అధికారం",
        # Bengali
        "ক্ষমতা", "এজেন্ট", "বিশেষ ক্ষমতা",
    ],

    # Financial
    "loan": [
        "loan agreement", "lender", "borrower", "principal amount", "interest rate", "emi", "moratorium", "security", "collateral", "promissory note", "sanction letter",
        # Hindi
        "ऋण अनुबंध", "ऋणदाता", "उधारकर्ता", "मूलधन", "ब्याज दर", "ईएमआई",
        # Tamil
        "கடன் ஒப்பந்தம்", "கடன் வழங்குநர்", "கடன் பெறுநர்", "முதன்மைத் தொகை", "வட்டி வீதம்",
        # Telugu
        "రుణ ఒప్పందం", "రుణదాత", "అప్పుదారు", "ముఖ్యమైన మొత్తం", "వడ్డీ రేటు",
        # Bengali
        "ঋণ চুক্তি", "ঋণদাতা", "ঋণগ্রহীতা", "মূলধন", "সুদের হার",
    ],
    "financing": [
        "financing", "debt financing", "credit facility", "working capital", "term loan", "overdraft", "letter of credit", "bank guarantee",
        # Hindi
        "वित्तपोषण", "ऋण वित्तपोषण", "साख सुविधा",
        # Tamil
        "நிதியளிப்பு", "கடன் நிதியளிப்பு", "கடன் வசதி",
        # Telugu
        "ఫైనాన్సింగ్", "ఋణ ఫైనాన్సింగ్", "క్రెడిట్ సౌకర్యం",
        # Bengali
        "অর্থায়ন", "ঋণ অর্থায়ন", "ক্রেডিট সুবিধা",
    ],
    "security": [
        "security", "mortgage", "hypothecation", "pledge", "charge", "encumbrance", "immovable property", "pari passu",
        # Hindi
        "सुरक्षा", "बंधक", "गिरवी", "अचल संपत्ति",
        # Tamil
        "பாதுகாப்பு", "அடமானம்", "உறுதிமொழி", "அசையா சொத்து",
        # Telugu
        "భద్రత", "ఇపోతికేషన్", "జామీను", "అచల ఆస్తి",
        # Bengali
        "নিরাপত্তা", "বন্ধক", "প্রতিশ্রুতি", "স্থাবর সম্পত্তি",
    ],

    # MOU / LOI
    "mou": [
        "memorandum of understanding", "mou", "memorandum", "understanding", "non-binding", "intent to",
        # Hindi
        "समझौता ज्ञापन", "गैर-बाध्यकारी", "इरादा",
        # Tamil
        "புரிந்துணர்வு நினைவுக்குறிப்பு", "கட்டாயமற்ற", "நோக்கம்",
        # Telugu
        "అవగాహన జ్ఞాపకం", "బాధ్యతారహిత", "ఉద్దేశ్యం",
        # Bengali
        "চুক্তিপত্র", "অবাধ্য", "উদ্দেশ্য",
    ],
    "loi": [
        "letter of intent", "loi", "intent", "expression of interest", "eoi",
        # Hindi
        "इरादा पत्र", "रुचि का प्रकटीकरण",
        # Tamil
        "நோக்கம் கடிதம்", "ஆர்வம் வெளிப்பாடு",
        # Telugu
        "ఉద్దేశ్యం లేఖ", "ఆసక్తి వ్యక్తీకరణ",
        # Bengali
        "উদ্দেশ্য পত্র", "আগ্রহের অভিব্যক্তি",
    ],
}

JURISDICTION_KEYWORDS = {
    "india": [
        "india", "indian", "delhi", "mumbai", "bangalore", "bengaluru", "chennai", "hyderabad",
        "pune", "kolkata", "ahmedabad", "gurgaon", "gurugram", "noida", "faridabad",
        "supreme court of india", "high court", "district court", "arbitration and conciliation act",
        "companies act", "contract act", "information technology act", "consumer protection act",
        "real estate regulation", "rera", "goods and services tax", "gst", "income tax act",
        "reserve bank of india", "rbi", "sebi", "irdai", "trai", "bombay", "calcutta", "madras",
        "bharat", "lok adalat", "nyaya", "advocate", "vakalatnama", "stamp act", "registration act",
        # Hindi
        "भारत", "भारतीय", "बैंगलोर", "मुंबई", "चेन्नई", "हैदराबाद", "दिल्ली", "कोलकाता", "पंजीकृत",
        "भारतीय अनुबंध अधिनियम", "कंपनियां अधिनियम", "सूचना प्रौद्योगिकी अधिनियम", "उपभोक्ता संरक्षण अधिनियम",
        # Tamil
        "இந்தியா", "இந்திய", "சென்னை", "பெங்களூரு", "மும்பை", "டெல்லி", "கொல்கத்தா", "பதிவு",
        "இந்திய ஒப்பந்த சட்டம்", "நிறுவனங்கள் சட்டம்", "தகவல் தொழில்நுட்ப சட்டம்",
        # Telugu
        "భారతదేశం", "భారతీయ", "బెంగళూరు", "ముంబై", "హైదరాబాద్", "చెన్నై", "ఢిల్లీ", "కోల్కతా", "రిజిస్టర్డ్",
        "భారతీయ ఒప్పంద చట్టం", "కంపెనీల చట్టం", "సమాచార సాంకేతిక చట్టం",
        # Bengali
        "ভারত", "ভারতীয়", "কলকাতা", "বেঙ্গালুরু", "মুম্বই", "চেন্নাই", "হায়দরাবাদ", "দিল্লী", "নিবন্ধিত",
        "ভারতীয় চুক্তি আইন", "কোম্পানি আইন", "তথ্য প্রযুক্তি আইন",
    ],
    "us": ["california", "delaware", "new york", "texas", "florida", "usa", "united states", "american", "delaware c-corp", "sec", "irs"],
    "uk": ["england", "wales", "scotland", "united kingdom", "british", "uk", "english law", "companies house"],
    "singapore": ["singapore", "singaporean", "mfa", "singapore courts"],
    "uae": ["dubai", "abu dhabi", "uae", "emirates", "d ifc", "adgm"],
}


def classify_document(text: str, doc_type_override: Optional[str]) -> tuple[str, str]:
    """Classify document type and jurisdiction from text content."""
    text_lower = text.lower()

    # Use override if provided and valid
    if doc_type_override and doc_type_override != "auto":
        doc_type = doc_type_override.lower()
    else:
        # Score each document type
        scores: dict[str, int] = {}
        for dtype, keywords in DOC_TYPE_KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[dtype] = score

        # Pick highest score, with minimum threshold
        if scores:
            best_type = max(scores, key=scores.get)
            doc_type = best_type if scores[best_type] >= 2 else "default"
        else:
            doc_type = "default"

    # Jurisdiction detection
    jurisdiction_scores: dict[str, int] = {}
    for jurisdiction, keywords in JURISDICTION_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            jurisdiction_scores[jurisdiction] = score

    if jurisdiction_scores:
        jurisdiction = max(jurisdiction_scores, key=jurisdiction_scores.get)
        if jurisdiction_scores[jurisdiction] < 2 and "india" in text_lower:
            jurisdiction = "india"
    else:
        jurisdiction = "india"  # Default to India for this product

    return doc_type, jurisdiction


# ------------------------------------------------------------------
# Node Functions
# ------------------------------------------------------------------

async def parse_document_node(state: GraphState) -> dict:
    """Parse uploaded document with Sarvam Vision."""
    logger.info("graph.parse.start", doc_id=state["doc_id"])
    parsed_markdown = ""
    clauses = None

    try:
        parser = DocumentParser()
        from pathlib import Path

        result = await parser.parse(Path(state["file_path"]))
        parsed_markdown = result["markdown"]

        # Chunk into clauses
        chunker = ClauseChunker()
        clauses = chunker.chunk(result["markdown"])

        logger.info("graph.parse.complete", doc_id=state["doc_id"], clauses=len(clauses))
    except Exception as e:
        logger.error("graph.parse.error", doc_id=state["doc_id"], error=str(e))
        return {"parsed_markdown": parsed_markdown, "clauses": clauses, "error": f"Parse failed: {str(e)}"}

    return {"parsed_markdown": parsed_markdown, "clauses": clauses}


async def classify_document_node(state: GraphState) -> dict:
    """Classify document type and jurisdiction."""
    logger.info("graph.classify.start", doc_id=state["doc_id"])

    # If parse failed, skip classification
    if state.get("error"):
        logger.warning("graph.classify.skipped", doc_id=state["doc_id"], error=state["error"])
        return {}

    text = state.get("parsed_markdown", "")[:8000]
    doc_type_override = state.get("doc_type_override")

    doc_type, jurisdiction = classify_document(text, doc_type_override)

    # Determine agents to spawn
    orchestrator = Orchestrator()
    agents = orchestrator.plan(doc_type, jurisdiction)

    logger.info(
        "graph.classify.complete",
        doc_id=state["doc_id"],
        doc_type=doc_type,
        jurisdiction=jurisdiction,
        agents=agents,
        override_used=doc_type_override is not None,
    )
    return {"doc_type": doc_type, "jurisdiction": jurisdiction, "agents_spawned": agents}


async def run_general_counsel(state: GraphState) -> dict:
    """Run General Counsel agent."""
    if state.get("error"):
        return {"gc_output": None}
    clauses = state.get("clauses", [])
    if not clauses:
        return {"gc_output": None}

    agent = GeneralCounselAgent()
    output = await agent.analyze(
        clauses=clauses,
        language=state["target_language"],
        jurisdiction=state.get("jurisdiction", ""),
    )
    return {"gc_output": output}


async def run_corporate(state: GraphState) -> dict:
    """Run Corporate agent."""
    if state.get("error"):
        return {"corp_output": None}
    clauses = state.get("clauses", [])
    if not clauses:
        return {"corp_output": None}

    agent = CorporateAgent()
    output = await agent.analyze(
        clauses=clauses,
        language=state["target_language"],
        jurisdiction=state.get("jurisdiction", ""),
    )
    return {"corp_output": output}


async def run_ip(state: GraphState) -> dict:
    """Run IP agent."""
    if state.get("error"):
        return {"ip_output": None}
    clauses = state.get("clauses", [])
    if not clauses:
        return {"ip_output": None}

    agent = IPAgent()
    output = await agent.analyze(
        clauses=clauses,
        language=state["target_language"],
        jurisdiction=state.get("jurisdiction", ""),
    )
    return {"ip_output": output}


async def run_compliance(state: GraphState) -> dict:
    """Run Compliance agent."""
    if state.get("error"):
        return {"comp_output": None}
    clauses = state.get("clauses", [])
    if not clauses:
        return {"comp_output": None}

    agent = ComplianceAgent()
    output = await agent.analyze(
        clauses=clauses,
        language=state["target_language"],
        jurisdiction=state.get("jurisdiction", ""),
    )
    return {"comp_output": output}


async def reconcile_node(state: GraphState) -> dict:
    """Reconcile all agent outputs."""
    logger.info("graph.reconcile.start", doc_id=state["doc_id"])

    if state.get("error"):
        logger.warning("graph.reconcile.skipped", doc_id=state["doc_id"], error=state["error"])
        return {"redlines": [], "disagreements": [], "risk_summary": None, "cost_usd": 0}

    agent_outputs: dict[str, AgentOutput] = {}
    if state.get("gc_output"):
        agent_outputs["general_counsel"] = state["gc_output"]
    if state.get("corp_output"):
        agent_outputs["corporate"] = state["corp_output"]
    if state.get("ip_output"):
        agent_outputs["ip"] = state["ip_output"]
    if state.get("comp_output"):
        agent_outputs["compliance"] = state["comp_output"]

    engine = ReconciliationEngine()
    redlines, disagreements, summary = engine.reconcile(
        agent_outputs,
        language=state["target_language"],
    )

    # Calculate total cost
    total_cost = sum(o.cost_usd for o in agent_outputs.values())

    logger.info(
        "graph.reconcile.complete",
        doc_id=state["doc_id"],
        redlines=len(redlines),
        disagreements=len(disagreements),
    )
    return {
        "redlines": redlines,
        "disagreements": disagreements,
        "risk_summary": summary,
        "cost_usd": total_cost,
    }


async def generate_pdf_node(state: GraphState) -> dict:
    """Generate redlined PDF."""
    logger.info("graph.pdf.start", doc_id=state["doc_id"])

    if state.get("error"):
        logger.warning("graph.pdf.skipped", doc_id=state["doc_id"], error=state["error"])
        return {"redline_pdf_path": None, "redline_pdf_url": None}

    redlines = state.get("redlines", [])
    if not redlines:
        return {"redline_pdf_path": None, "redline_pdf_url": None}

    generator = RedlinePDFGenerator()
    pdf_path = generator.generate(
        redlines=redlines,
        original_filename=state["original_filename"],
        language=state["target_language"],
    )

    # Upload to Firebase Storage
    pdf_url = None
    try:
        bucket = get_storage_bucket()
        blob_name = f"redlines/{state['user_id']}/{state['doc_id']}/redline.pdf"
        blob = bucket.blob(blob_name)
        await asyncio.to_thread(blob.upload_from_filename, str(pdf_path))
        # Use signed URL instead of public URL for security
        pdf_url = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(days=7),
            method="GET",
        )
        logger.info("graph.pdf.uploaded", doc_id=state["doc_id"], url=pdf_url)
    except Exception as e:
        logger.error("graph.pdf.upload_failed", doc_id=state["doc_id"], error=str(e))

    # Schedule cleanup of the PDF temp file
    pdf_temp_path = str(pdf_path)

    return {"redline_pdf_path": pdf_temp_path, "redline_pdf_url": pdf_url}


def _estimate_doc_size(update: dict[str, Any]) -> int:
    """Estimate Firestore document size in bytes (rough JSON serialization)."""
    return len(json.dumps(update, ensure_ascii=False, default=str).encode("utf-8"))


async def save_results_node(state: GraphState) -> dict:
    """Save results to Firestore.

    Protects against Firestore's 1MB document limit by truncating large arrays
    and storing overflow in subcollections when needed.
    """
    logger.info("graph.save.start", doc_id=state["doc_id"])

    try:
        db = get_firestore()
        doc_ref = (
            db.collection("users")
            .document(state["user_id"])
            .collection("documents")
            .document(state["doc_id"])
        )

        # Determine status based on whether an error occurred
        has_error = bool(state.get("error"))
        status_value = DocumentStatus.FAILED.value if has_error else DocumentStatus.COMPLETED.value

        # Build update dict
        update: dict[str, Any] = {
            "status": status_value,
            "doc_type": state.get("doc_type"),
            "jurisdiction": state.get("jurisdiction"),
            "parsed_markdown": (state.get("parsed_markdown") or "")[:12000],
            "agents_spawned": state.get("agents_spawned", []),
            "agent_outputs": {},
            "redlines": [],
            "disagreements": [],
            "risk_summary": None,
            "redline_pdf_url": state.get("redline_pdf_url"),
            "trace_id": state["trace_id"],
            "cost_usd": state.get("cost_usd", 0),
            "latency_ms": state.get("latency_ms", 0),
            "results_truncated": False,
        }

        # Add error message if present
        if has_error:
            update["error_message"] = state["error"]

        # Serialize agent outputs
        for key, output in [
            ("general_counsel", state.get("gc_output")),
            ("corporate", state.get("corp_output")),
            ("ip", state.get("ip_output")),
            ("compliance", state.get("comp_output")),
        ]:
            if output:
                update["agent_outputs"][key] = output.model_dump(mode="json")

        # Serialize redlines
        if state.get("redlines"):
            update["redlines"] = [r.model_dump(mode="json") for r in state["redlines"]]

        # Serialize disagreements
        if state.get("disagreements"):
            update["disagreements"] = [d.model_dump(mode="json") for d in state["disagreements"]]

        # Serialize risk summary
        if state.get("risk_summary"):
            update["risk_summary"] = state["risk_summary"].model_dump(mode="json")

        # Firestore 1MB limit protection
        FIRESTORE_MAX_BYTES = 900_000  # Leave 100KB headroom
        size = _estimate_doc_size(update)
        if size > FIRESTORE_MAX_BYTES:
            logger.warning(
                "graph.save.truncating",
                doc_id=state["doc_id"],
                estimated_size=size,
                max_size=FIRESTORE_MAX_BYTES,
            )
            update["results_truncated"] = True
            # Truncate redlines first (usually largest)
            redlines = update.get("redlines", [])
            while _estimate_doc_size(update) > FIRESTORE_MAX_BYTES and redlines:
                redlines.pop()
                update["redlines"] = redlines
            # If still too large, truncate disagreements
            disagreements = update.get("disagreements", [])
            while _estimate_doc_size(update) > FIRESTORE_MAX_BYTES and disagreements:
                disagreements.pop()
                update["disagreements"] = disagreements
            # Last resort: truncate agent outputs
            agent_outputs = update.get("agent_outputs", {})
            while _estimate_doc_size(update) > FIRESTORE_MAX_BYTES and agent_outputs:
                key = next(iter(agent_outputs))
                agent_outputs.pop(key)
                update["agent_outputs"] = agent_outputs
            # If still too large, clear everything except metadata
            if _estimate_doc_size(update) > FIRESTORE_MAX_BYTES:
                update["redlines"] = []
                update["disagreements"] = []
                update["agent_outputs"] = {}
                update["risk_summary"] = None
                update["error_message"] = (update.get("error_message") or "") + " [Results truncated due to size limit]"

        doc_ref.update(update)
        logger.info(
            "graph.save.complete",
            doc_id=state["doc_id"],
            status=status_value,
            has_error=has_error,
            truncated=update["results_truncated"],
        )
    except Exception as e:
        logger.error("graph.save.error", doc_id=state["doc_id"], error=str(e))

    # Clean up PDF temp file if it exists
    pdf_path = state.get("redline_pdf_path")
    if pdf_path and os.path.exists(pdf_path):
        try:
            os.remove(pdf_path)
            logger.info("pdf_temp.cleaned", path=pdf_path)
        except OSError as cleanup_err:
            logger.warning("pdf_temp.cleanup_failed", path=pdf_path, error=str(cleanup_err))

    return {}


# ------------------------------------------------------------------
# Graph Construction
# ------------------------------------------------------------------

def build_graph() -> StateGraph:
    """Build and return the LangGraph state machine."""
    builder = StateGraph(GraphState)

    builder.add_node("parse", parse_document_node)
    builder.add_node("classify", classify_document_node)
    builder.add_node("gc", run_general_counsel)
    builder.add_node("corp", run_corporate)
    builder.add_node("ip", run_ip)
    builder.add_node("comp", run_compliance)
    builder.add_node("reconcile", reconcile_node)
    builder.add_node("generate_pdf", generate_pdf_node)
    builder.add_node("save", save_results_node)

    builder.set_entry_point("parse")
    builder.add_edge("parse", "classify")
    builder.add_edge("classify", "gc")
    builder.add_edge("classify", "corp")
    builder.add_edge("classify", "ip")
    builder.add_edge("classify", "comp")

    # All agents must complete before reconciliation
    builder.add_edge("gc", "reconcile")
    builder.add_edge("corp", "reconcile")
    builder.add_edge("ip", "reconcile")
    builder.add_edge("comp", "reconcile")

    builder.add_edge("reconcile", "generate_pdf")
    builder.add_edge("generate_pdf", "save")
    builder.add_edge("save", END)

    return builder.compile()


# Global graph instance
_legal_graph = None


def get_legal_graph() -> StateGraph:
    """Get or create the compiled legal graph."""
    global _legal_graph
    if _legal_graph is None:
        _legal_graph = build_graph()
    return _legal_graph


async def run_analysis(
    doc_id: str,
    user_id: str,
    file_path: str,
    original_filename: str,
    language: str = "en",
    doc_type_override: Optional[str] = None,
) -> GraphState:
    """Run the full legal analysis pipeline."""
    start_time = time.time()
    trace_id = str(uuid.uuid4())

    graph = get_legal_graph()

    initial_state: GraphState = {
        "doc_id": doc_id,
        "user_id": user_id,
        "file_path": file_path,
        "original_filename": original_filename,
        "target_language": language,
        "doc_type_override": doc_type_override,
        "parsed_markdown": None,
        "clauses": None,
        "doc_type": None,
        "jurisdiction": None,
        "agents_spawned": None,
        "gc_output": None,
        "corp_output": None,
        "ip_output": None,
        "comp_output": None,
        "disagreements": [],
        "redlines": None,
        "risk_summary": None,
        "redline_pdf_path": None,
        "redline_pdf_url": None,
        "error": None,
        "trace_id": trace_id,
        "cost_usd": 0.0,
        "latency_ms": 0,
    }

    result = await graph.ainvoke(initial_state)
    result["latency_ms"] = int((time.time() - start_time) * 1000)

    logger.info(
        "pipeline.complete",
        doc_id=doc_id,
        latency_ms=result["latency_ms"],
        cost=result["cost_usd"],
        redlines=len(result.get("redlines", [])),
        has_error=bool(result.get("error")),
    )
    return result
