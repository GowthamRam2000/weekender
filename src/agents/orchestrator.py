"""Orchestrator agent that spawns specialists dynamically."""

import structlog

from src.config import get_settings

logger = structlog.get_logger()

# Map document types to required agents
DOC_TYPE_AGENTS = {
    # Software / SaaS
    "saas": ["general_counsel", "corporate", "ip", "compliance"],
    "software_license": ["general_counsel", "corporate", "ip", "compliance"],
    "api_agreement": ["general_counsel", "corporate", "ip", "compliance"],

    # Confidentiality
    "nda": ["corporate", "ip", "compliance"],
    "mnda": ["corporate", "ip", "compliance"],
    "confidentiality": ["corporate", "ip", "compliance"],

    # Employment
    "employment": ["general_counsel", "corporate", "compliance"],
    "offer_letter": ["general_counsel", "corporate", "compliance"],
    "consultancy": ["general_counsel", "corporate", "compliance", "ip"],
    "retainer": ["general_counsel", "corporate", "compliance"],

    # Real Estate
    "rent_agreement": ["general_counsel", "corporate", "compliance"],
    "lease": ["general_counsel", "corporate", "compliance"],
    "sale_deed": ["general_counsel", "corporate", "compliance"],
    "construction": ["general_counsel", "corporate", "compliance"],
    "development": ["general_counsel", "corporate", "compliance"],

    # Commercial
    "vendor": ["general_counsel", "corporate", "compliance"],
    "service": ["general_counsel", "corporate", "compliance"],
    "supply": ["general_counsel", "corporate", "compliance"],
    "distributor": ["general_counsel", "corporate", "compliance"],
    "franchise": ["general_counsel", "corporate", "ip", "compliance"],
    "mou": ["general_counsel", "corporate"],
    "loi": ["general_counsel", "corporate"],

    # Partnership / Corporate
    "partnership": ["general_counsel", "corporate", "compliance"],
    "llp": ["general_counsel", "corporate", "compliance"],
    "shareholder": ["general_counsel", "corporate", "compliance"],
    "investment": ["general_counsel", "corporate", "compliance"],

    # IP
    "ip_assignment": ["general_counsel", "ip", "compliance"],
    "licensing": ["general_counsel", "ip", "compliance"],
    "technology_transfer": ["general_counsel", "ip", "compliance"],

    # Power / Authorization
    "power_of_attorney": ["general_counsel", "compliance"],

    # Financial
    "loan": ["general_counsel", "corporate", "compliance"],
    "financing": ["general_counsel", "corporate", "compliance"],
    "security": ["general_counsel", "corporate", "compliance"],

    # Default
    "default": ["general_counsel", "corporate", "ip", "compliance"],
}


def get_agents_for_doc_type(doc_type: str | None) -> list[str]:
    """Determine which agents to spawn based on document type."""
    if not doc_type:
        return DOC_TYPE_AGENTS["default"]
    return DOC_TYPE_AGENTS.get(doc_type.lower(), DOC_TYPE_AGENTS["default"])


class Orchestrator:
    """Orchestrator that plans and delegates to specialist agents."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def plan(self, doc_type: str | None, jurisdiction: str | None) -> list[str]:
        """Plan which agents to spawn."""
        agents = get_agents_for_doc_type(doc_type)
        logger.info(
            "orchestrator.plan",
            doc_type=doc_type,
            jurisdiction=jurisdiction,
            agents=agents,
        )
        return agents
