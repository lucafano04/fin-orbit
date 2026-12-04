"""Stateless PDF generator for NEO Impact Insurance policies using fpdf2."""
from __future__ import annotations

from pathlib import Path
from fpdf import FPDF

from app.schemas.policy import (
    EsaCoverageResponse,
    PolicyPdfRequest,
    RangeCoverageResponse,
)

_COVERAGE_TYPE_LABELS = {
    1: "Person",
    2: "Building",
    3: "Event",
}

_DEJAVU_REGULAR_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]
_DEJAVU_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]


def _find_font(candidates: list[str]) -> str | None:
    for path in candidates:
        if Path(path).is_file():
            return path
    return None


class PolicyPDF(FPDF):
    """Custom FPDF subclass with Fin-Orbit header, footer, and Unicode (€) font."""

    def __init__(self, policy_id: str) -> None:
        super().__init__()
        self._policy_id = policy_id
        self._font_family = self._register_fonts()
        self.set_auto_page_break(auto=True, margin=18)

    def _register_fonts(self) -> str:
        regular = _find_font(_DEJAVU_REGULAR_PATHS)
        bold = _find_font(_DEJAVU_BOLD_PATHS)
        if regular and bold:
            self.add_font("DejaVu", "", regular)
            self.add_font("DejaVu", "B", bold)
            return "DejaVu"
        return "Helvetica"

    def _fmt_eur(self, amount: float) -> str:
        formatted = f"{amount:,.2f} €"
        if self._font_family == "Helvetica":
            return f"EUR {amount:,.2f}"
        return formatted

    def header(self) -> None:
        self.set_fill_color(15, 23, 42)  # dark slate header bar
        self.rect(0, 0, 210, 26, style="F")

        self.set_xy(12, 6)
        self.set_font(self._font_family, "B", 15)
        self.set_text_color(255, 255, 255)
        self.cell(0, 7, "FIN-ORBIT  |  NEO Impact Insurance Policy")

        self.set_xy(12, 14)
        self.set_font(self._font_family, "", 9)
        self.set_text_color(203, 213, 225)
        self.cell(0, 6, f"Certificate ID: {self._policy_id}")

        self.set_text_color(15, 23, 42)
        self.set_y(32)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_font(self._font_family, "", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Fin-Orbit Insurance  •  Page {self.page_no()}/{{nb}}", align="C")


def _section_title(pdf: PolicyPDF, title: str) -> None:
    pdf.ln(3)
    pdf.set_font(pdf._font_family, "B", 11)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def _kv_row(pdf: PolicyPDF, label: str, value: str) -> None:
    pdf.set_font(pdf._font_family, "B", 9.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(52, 6.5, label)
    pdf.set_font(pdf._font_family, "", 9.5)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 6.5, value, new_x="LMARGIN", new_y="NEXT")


def generate_policy_pdf(policy: PolicyPdfRequest) -> bytes:
    """Render a complete PDF certificate for the given policy and return raw bytes."""
    pdf = PolicyPDF(policy_id=str(policy.id))
    pdf.alias_nb_pages()
    pdf.add_page()

    # 1. Policy Summary
    _section_title(pdf, "Policy Summary")
    _kv_row(pdf, "Policy ID:", str(policy.id))
    _kv_row(pdf, "Quote ID:", str(policy.quote_id))
    if policy.user_id:
        _kv_row(pdf, "Policyholder ID:", str(policy.user_id))
    _kv_row(pdf, "Policy Type:", policy.policy_type.upper())
    _kv_row(pdf, "Status:", policy.status.upper())
    _kv_row(pdf, "Coverage Period:", f"{policy.coverage_start_date}  ->  {policy.coverage_end_date}")
    _kv_row(pdf, "Total Premium:", pdf._fmt_eur(policy.total_premium))
    _kv_row(pdf, "Issued At (UTC):", policy.created_at.strftime("%Y-%m-%d %H:%M:%S UTC"))
    _kv_row(pdf, "Expires At (UTC):", policy.expires_at.strftime("%Y-%m-%d %H:%M:%S UTC"))

    # 2. Coverage Details
    cov = policy.coverage
    if isinstance(cov, EsaCoverageResponse):
        _section_title(pdf, f"ESA Risk Coverage ({len(cov.items)} item(s))")
        for idx, item in enumerate(cov.items, start=1):
            label = _COVERAGE_TYPE_LABELS.get(item.coverage_type, str(item.coverage_type))
            name = item.object.name or item.object.designation
            pdf.set_font(pdf._font_family, "B", 9.5)
            pdf.set_text_color(15, 23, 42)
            pdf.cell(
                0,
                6.5,
                f"{idx}. {name} ({item.object.designation})  [{item.insurance_type.upper()}]",
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_font(pdf._font_family, "", 9)
            pdf.set_text_color(51, 65, 85)
            pdf.cell(
                0,
                5.5,
                f"    Type: {label}  |  Coverage: {pdf._fmt_eur(item.coverage_amount)}  |  Premium: {pdf._fmt_eur(item.premium)}",
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.cell(
                0,
                5.5,
                f"    Active: {item.coverage_start_date} -> {item.coverage_end_date}  |  VI Max: {item.object.vi_max_at.strftime('%Y-%m-%d %H:%M UTC')}",
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.ln(1.5)

    elif isinstance(cov, RangeCoverageResponse):
        _section_title(pdf, "Range Coverage Details")
        label = _COVERAGE_TYPE_LABELS.get(cov.coverage_type, str(cov.coverage_type))
        _kv_row(pdf, "Coverage Type:", label)
        _kv_row(pdf, "Coverage Amount:", pdf._fmt_eur(cov.coverage_amount))
        _kv_row(pdf, "Duration:", f"{cov.duration_days} day(s)")

        if cov.nasa_items:
            _section_title(pdf, f"NASA Close Approaches Covered ({len(cov.nasa_items)})")
            for idx, item in enumerate(cov.nasa_items, start=1):
                pdf.set_font(pdf._font_family, "", 9)
                pdf.set_text_color(51, 65, 85)
                pdf.cell(
                    0,
                    5.5,
                    f"{idx}. {item.object.name}  |  {item.object.close_approach_at.strftime('%Y-%m-%d %H:%M UTC')}  |  Premium: {pdf._fmt_eur(item.premium)}",
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

        if cov.esa_items:
            _section_title(pdf, f"ESA Risk Objects in Range ({len(cov.esa_items)})")
            for idx, item in enumerate(cov.esa_items, start=1):
                name = item.object.name or item.object.designation
                pdf.set_font(pdf._font_family, "", 9)
                pdf.set_text_color(51, 65, 85)
                pdf.cell(
                    0,
                    5.5,
                    f"{idx}. {name} ({item.object.designation})  |  Premium: {pdf._fmt_eur(item.premium)}",
                    new_x="LMARGIN",
                    new_y="NEXT",
                )

    return bytes(pdf.output())
