"""Redline PDF generator with guardrails banner."""

import tempfile
from pathlib import Path
from typing import Any

import structlog
from fpdf import FPDF

from src.config import get_settings
from src.i18n.prompts import get_guardrail
from src.models import Redline, RiskRating

logger = structlog.get_logger()

# Risk colors
RISK_COLORS = {
    RiskRating.CRITICAL: (220, 38, 38),    # red-600
    RiskRating.HIGH: (234, 88, 12),        # orange-600
    RiskRating.MEDIUM: (234, 179, 8),      # yellow-500
    RiskRating.LOW: (34, 197, 94),         # green-500
    RiskRating.OK: (100, 116, 139),        # slate-500
}

# Try to locate a Unicode font on the system
_UNICODE_FONT_PATHS = [
    "/Library/Fonts/Arial Unicode.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _find_unicode_font() -> str | None:
    for p in _UNICODE_FONT_PATHS:
        if Path(p).exists():
            return p
    return None


class RedlinePDF(FPDF):
    """Custom PDF class for redlined contracts."""

    def __init__(self, language: str = "en") -> None:
        super().__init__()
        self.language = language
        self.guardrail = get_guardrail(language)
        self.set_auto_page_break(auto=True, margin=20)
        self._unicode_font = _find_unicode_font()
        if self._unicode_font:
            self.add_font("UnicodeFont", "", self._unicode_font, uni=True)
            self.add_font("UnicodeFont", "B", self._unicode_font, uni=True)
            self.add_font("UnicodeFont", "I", self._unicode_font, uni=True)

    def _set_font(self, family: str = "Helvetica", style: str = "", size: int = 10) -> None:
        """Set font, falling back to Unicode font if available."""
        if self._unicode_font:
            self.set_font("UnicodeFont", style, size)
        else:
            self.set_font(family, style, size)

    def header(self) -> None:
        """Add header with guardrails banner on every page."""
        # Guardrails banner
        self.set_fill_color(254, 242, 242)  # red-50
        self.set_draw_color(220, 38, 38)    # red-600
        self.set_line_width(0.5)
        self.rect(10, 8, 190, 12, style="DF")

        self._set_font("Helvetica", "B", 10)
        self.set_text_color(185, 28, 28)    # red-700
        self.set_xy(10, 12)
        self.cell(190, 0, self.guardrail, align="C")

        self.ln(18)

    def footer(self) -> None:
        """Add page footer."""
        self.set_y(-15)
        self._set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


class RedlinePDFGenerator:
    """Generate redlined PDF documents."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def generate(
        self,
        redlines: list[Redline],
        original_filename: str,
        language: str = "en",
    ) -> Path:
        """Generate a redlined PDF and return its path."""
        pdf = RedlinePDF(language=language)
        pdf.add_page()
        pdf._set_font("Helvetica", "B", 16)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 10, "Contract Analysis Report", ln=True)
        pdf._set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"Document: {original_filename}", ln=True)
        pdf.ln(5)

        # Risk summary box
        critical = sum(1 for r in redlines if r.risk_rating == RiskRating.CRITICAL)
        high = sum(1 for r in redlines if r.risk_rating == RiskRating.HIGH)
        medium = sum(1 for r in redlines if r.risk_rating == RiskRating.MEDIUM)
        low = sum(1 for r in redlines if r.risk_rating == RiskRating.LOW)

        pdf.set_fill_color(241, 245, 249)
        pdf.rect(10, pdf.get_y(), 190, 30, style="F")
        pdf.set_xy(15, pdf.get_y() + 5)
        pdf._set_font("Helvetica", "B", 11)
        pdf.cell(0, 6, "Risk Summary", ln=True)
        pdf._set_font("Helvetica", "", 10)
        pdf.set_x(15)
        pdf.cell(0, 6, f"Critical: {critical} | High: {high} | Medium: {medium} | Low: {low}", ln=True)
        pdf.ln(10)

        # Redlines
        pdf._set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, f"Changes & Recommendations ({len(redlines)})", ln=True)
        pdf.ln(2)

        for redline in redlines:
            self._add_redline(pdf, redline)

        # Save
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            output_path = Path(f.name)

        pdf.output(str(output_path))
        logger.info("pdf.generated", path=str(output_path), redlines=len(redlines))
        return output_path

    def _add_redline(self, pdf: RedlinePDF, redline: Redline) -> None:
        """Add a single redline entry to the PDF."""
        color = RISK_COLORS.get(redline.risk_rating, (100, 116, 139))

        # Risk badge
        pdf.set_fill_color(*color)
        pdf.set_text_color(255, 255, 255)
        pdf._set_font("Helvetica", "B", 9)
        badge_text = f" {redline.risk_rating.value.upper()} "
        pdf.cell(pdf.get_string_width(badge_text) + 4, 8, badge_text, fill=True, ln=True)

        # Clause ID
        pdf.set_text_color(15, 23, 42)
        pdf._set_font("Helvetica", "B", 10)
        pdf.cell(0, 6, f"Clause: {redline.clause_id}", ln=True)

        # Original text (strikethrough style)
        pdf._set_font("Helvetica", "", 9)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 5, "Original:", ln=True)
        pdf.set_text_color(15, 23, 42)
        pdf.multi_cell(0, 5, redline.original[:800])
        pdf.ln(1)

        # Proposed text (highlighted)
        if redline.proposed and redline.proposed != redline.original:
            pdf.set_fill_color(220, 252, 231)  # green-100
            pdf.set_text_color(21, 128, 61)    # green-700
            pdf.cell(0, 5, "Proposed:", ln=True)
            pdf.set_text_color(15, 23, 42)
            pdf.multi_cell(0, 5, redline.proposed[:800], fill=True)
            pdf.ln(1)

        # Rationale
        pdf._set_font("Helvetica", "I", 9)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(0, 5, f"Rationale: {redline.rationale[:500]}")

        # Citations
        if redline.citations:
            pdf._set_font("Helvetica", "", 8)
            pdf.set_text_color(71, 85, 105)
            cites = ", ".join(c.source for c in redline.citations[:3])
            pdf.cell(0, 5, f"Citations: {cites}", ln=True)

        pdf.ln(5)
        # Separator line
        pdf.set_draw_color(226, 232, 240)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)
