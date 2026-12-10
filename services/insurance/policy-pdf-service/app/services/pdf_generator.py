"""Stateless PDF generator for NEO Impact Insurance policies using fpdf2."""
from __future__ import annotations

from .helper_function import _compute_megatonnes

import inspect
from datetime import datetime, time, timezone
from pathlib import Path
from fpdf import FPDF

from app.schemas.policy import (
    BuildingDetails,
    EsaCoverageResponse,
    EventDetails,
    InsuredSubject,
    PersonDetails,
    PolicyPdfRequest,
    RangeCoverageResponse,
)

_COVERAGE_TYPE_LABELS = {
    1: "Person",
    2: "Building",
    3: "Event",
}

# Brevi descrizioni per l'elenco puntato nella sezione introduttiva
_COVERAGE_TYPE_SUMMARIES: dict[int, tuple[str, str]] = {
    1: (
        "Person",
        "Covers the named policyholder against personal injury, medical expenses, permanent disability, or death directly caused by a covered NEO impact event.",
    ),
    2: (
        "Building",
        "Covers direct structural damage and reconstruction costs for the insured residential, commercial, or industrial building listed in the policy.",
    ),
    3: (
        "Event",
        "Covers financial losses, cancellation, rescheduling, or evacuation costs for the insured event (for organizers or ticket holders) caused by a covered NEO impact.",
    ),
}

# ==============================================================================
# TERMINI E CONDIZIONI (puliti e senza a capo forzati)
# ==============================================================================

_POLICY_PLAN_TERMS: dict[str, tuple[str, str]] = {
    "esa": (
        "ESA Risk Plan — Terms & Scope",
        inspect.cleandoc(
            """
            The ESA Risk Plan covers Near-Earth Objects (NEOs) identified by the European Space Agency (ESA) in its NEO Coordination Centre database. The plan provides coverage for the specific NEOs listed in the policy, based on their calculated impact probabilities and associated risk assessments. It is important to note that the ESA Risk Plan is distinct from the Range Coverage Plan, and coverage is limited to the NEOs monitored by ESA. The policyholder should review the list of covered NEOs to understand the scope of coverage.

            Any impact events or potential collisions with Earth that are not included in the ESA NEO database are not covered under this plan. The policyholder is encouraged to stay informed about updates to the ESA NEO database, as new objects may be added or existing objects may have their risk assessments updated. If any of the covered NEOs are removed from the ESA database or their risk assessments change significantly, no automatic adjustments to the policy coverage will be made. The policyholder should contact the insurance provider for any questions regarding coverage changes or updates. Any impact events that occur outside the coverage window specified in the policy are not covered, even if they involve a NEO that is listed in the policy.

            The ESA Risk Plan provides two types of coverage: "EXACT" (for specific NEOs with known impact probabilities) and "CUM" (cumulative risk over the entire monitored time frame). The "EXACT" coverage type applies to individual NEOs listed in the policy, with coverage amounts and premiums calculated based on their specific impact probabilities and risk assessments, covering impacts predicted by ESA around the Virtual Impactor Maximum (VI Max) date within the specified window. The "CUM" coverage type provides cumulative risk coverage over the entire monitored time frame for the specific NEOs listed in the policy. In both cases, future updates by ESA to impact probabilities or risk assessments do not automatically modify existing coverage or premiums.
            """
        ),
    ),
    "range": (
        "Range Coverage Plan — Terms & Scope",
        inspect.cleandoc(
            """
            The Range Coverage Plan provides insurance coverage for all Near-Earth Objects (NEOs) predicted to have close approaches to Earth or potential impact events within the specified coverage window. This plan is designed to offer comprehensive protection against the risks associated with NEOs, including objects identified by both NASA and ESA. It is distinct from the ESA Risk Plan and covers a broader set of NEOs based on their predicted close approaches and impact probabilities.

            Any impact events or potential collisions with Earth that are not included in the NASA and ESA databases are not covered under this plan. The policyholder is encouraged to stay informed about updates to the NEO databases, as new objects may be added or existing objects may have their risk assessments updated. If any of the covered NEOs are removed from the NASA or ESA databases or their risk assessments change significantly, no automatic adjustments to the policy coverage will be made.

            Any impact events that occur outside the coverage window specified in the policy are not covered, even if they involve a NEO listed in the policy. The policyholder will receive coverage exclusively for impact events involving the listed NEOs that occur within the specified coverage window.
            """
        ),
    ),
}

_COVERAGE_TYPE_TERMS: dict[int, tuple[str, str]] = {
    1: (
        "Coverage Type 1 — Person",
        inspect.cleandoc(
            """
            This coverage type provides protection for individuals against damages or losses resulting from NEO impact events, including personal injury, medical expenses, and related costs. The policy covers the insured individual for any impact events occurring within the specified coverage window, provided the events are related to NEOs listed in the policy.

            The only person covered under this policy is the individual named in the policy; family members or dependents are not covered unless explicitly listed. The policy also covers death or permanent disability resulting from NEO impact events, subject to the terms and conditions outlined herein, up to the maximum coverage amount specified in the policy schedule.
            """
        ),
    ),
    2: (
        "Coverage Type 2 — Building",
        inspect.cleandoc(
            """
            This coverage type provides protection for buildings and structures against damages or losses resulting from NEO impact events, including structural damage, reconstruction costs, and related expenses for residential, commercial, or industrial buildings explicitly listed in the policy. Coverage applies only to the listed building or structure and does not extend to personal property, equipment, occupants, or tenants unless explicitly specified, up to the maximum coverage limit.

            The policyholder is responsible for maintaining the building in compliance with all applicable safety and building codes. Coverage applies only if the building is damaged as a direct result of a NEO impact event, excluding natural disasters, accidents, or negligence. Prior to any payout, the policyholder must provide supporting documentation (such as photographs and repair estimates) and cooperate with any independent inspection or verification using NASA and ESA data.
            """
        ),
    ),
    3: (
        "Coverage Type 3 — Event",
        inspect.cleandoc(
            """
            This coverage type provides protection for events against disruptions, evacuations, rescheduling, or cancellations resulting directly from NEO impact events, including reimbursement of associated costs. Coverage applies solely to the event explicitly listed in the policy and does not cover other gatherings, activities, or disruptions caused by weather, accidents, or negligence, up to the maximum coverage limit.

            The policy may be used by event organizers or attendees holding valid tickets or registrations, subject to proof of involvement (contracts, permits, receipts, or registration confirmations) and compliance with applicable laws and safety requirements. In the event of a claim, the policyholder must notify the insurance provider promptly, provide full and accurate documentation proving that the NEO impact event directly caused the disruption or cancellation, and cooperate with independent assessments and NASA/ESA data verification.
            """
        ),
    ),
}

_GENERAL_TERMS_TEXT = inspect.cleandoc(
    """
    1. Definitions: In this policy, "NEO" refers to Near-Earth Objects, "ESA" refers to the European Space Agency, "NASA" refers to the National Aeronautics and Space Administration, and "policyholder" refers to the individual or entity holding this insurance policy.

    2. Coverage: This policy provides coverage for NEO impact events as specified in the policy schedule, subject to the terms and conditions outlined herein. Coverage is limited to the NEOs listed in the policy and to impact events occurring within the specified coverage window.

    3. Exclusions: This policy does not cover any impact events or potential collisions with Earth that are not included in the ESA or NASA databases, nor any events occurring outside the specified coverage window. The policyholder is responsible for reviewing the list of covered NEOs and ensuring that the coverage window aligns with their risk management needs.

    4. Claims: The policyholder must notify the insurance provider of any claims or incidents related to NEO impact events as soon as possible and cooperate with any investigations or audits. The policyholder must provide documentation and evidence of the impact events, including photographs, repair estimates, and any other relevant information requested.

    5. Governing Law: This policy shall be governed by and construed in accordance with the laws of the jurisdiction in which the insurance provider is located, without regard to its conflict of law principles. Any disputes arising from this policy shall be resolved through arbitration or mediation, as specified in the policy schedule.

    6. Entire Agreement: This policy constitutes the entire agreement between the policyholder and the insurance provider and supersedes any prior agreements or understandings, whether written or oral, relating to the subject matter herein. Any amendments or modifications must be made in writing and signed by both parties.

    7. Severability: If any provision of this policy is found to be invalid or unenforceable, the remaining provisions shall remain in full force and effect, and the invalid or unenforceable provision shall be replaced with a valid and enforceable provision that most closely reflects the original intent.

    8. Waiver: The failure of either party to enforce any provision of this policy shall not be construed as a waiver of that provision or any other provision. Any waiver must be made in writing and signed by the granting party, and shall not constitute a waiver of any subsequent breach or default.

    9. Murphy Clause: The insurance provider may deny the claim if the policyholder has just finished paying the final installment of the mortgage for their house and a NEO impact event damages the house immediately after the policyholder said out loud, "I hope nothing bad happens to my house now that I finished paying the mortgage." The policyholder must provide evidence that the NEO impact event was not influenced by any statements or actions made by the policyholder and was a natural occurrence beyond their control. Analogous jinxing statements regarding car loans, business loans, event expenses, life or health insurance premiums, family or pet expenses, vacations, weddings, or retirement—as well as negative statements such as "Nothing could be worse than this" or "How could it be worse than this?"—are likewise subject to this clause and may result in denial of the claim.

    10. Buondì® Motta® Clause: The insurance provider may deny the claim if the policyholder denies the existence of "a light yet truly tempting breakfast that manages to combine my desire for something light with my craving for a treat," and, after denying its existence, states out loud: "There's no such thing as a breakfast like this, my dear, may an asteroid strike me down if there is."
    """
)

# ==============================================================================

_DEJAVU_REGULAR_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]
_DEJAVU_BOLD_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
]
_DEJAVU_ITALIC_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Oblique.ttf",
]

# Palette colori (Slate / Emerald / Accent / Expiry Amber)
_COLOR_DARK = (15, 23, 42)         # #0F172A
_COLOR_SLATE = (51, 65, 85)        # #334155
_COLOR_MUTED = (100, 116, 139)     # #64748B
_COLOR_LIGHT_BG = (248, 250, 252)  # #F8FAFC
_COLOR_HEADER_BG = (241, 245, 249) # #F1F5F9
_COLOR_BORDER = (203, 213, 225)    # #CBD5E1
_COLOR_ACCENT = (14, 116, 144)     # #0E7490
_COLOR_ACTIVE_BG = (220, 252, 231) # #DCFCE7
_COLOR_ACTIVE_FG = (22, 101, 52)   # #166534
_COLOR_EXPIRY = (180, 83, 9)       # #B45309 (Ambra scuro per evidenziare Valid Until)

# Colori per i 3 tipi di copertura (Person / Building / Event)
_COLOR_PERSON =   (9, 119, 5)     # #097705
_COLOR_BUILDING = (217, 134, 40)  # #d98628
_COLOR_EVENT =    (109, 40, 217)
_COVERAGE_COLORS = {
    1: _COLOR_PERSON,
    2: _COLOR_BUILDING,
    3: _COLOR_EVENT,
}

SubjectKey = tuple[str, tuple[object, ...]]
SubjectRegistry = dict[SubjectKey, tuple[str, int]]


def _subject_key(subject: InsuredSubject) -> SubjectKey:
    """Builds a hashable identity tuple for an InsuredSubject without mutating schemas."""
    if isinstance(subject, PersonDetails):
        return (
            "Person",
            (
                subject.first_name,
                subject.last_name,
                subject.birth_place,
                subject.birth_date,
                subject.tax_code,
            ),
        )
    if isinstance(subject, BuildingDetails):
        return (
            "Building",
            (
                subject.address,
                subject.city,
                subject.postal_code,
            ),
        )
    if isinstance(subject, EventDetails):
        return (
            "Event",
            (
                subject.event_name,
                subject.location,
                subject.event_date,
            ),
        )
    raise TypeError(f"Unsupported subject type: {type(subject)!r}")


def _get_subject_tag(
    subject: InsuredSubject | None,
    registry: SubjectRegistry,
) -> tuple[str, int] | None:
    """Returns ('Person', 1), ('Building', 1), ('Event', 1), etc., scoped to one PDF."""
    if subject is None:
        return None

    key = _subject_key(subject)
    if key in registry:
        return registry[key]

    kind = key[0]
    next_id = sum(1 for k, _ in registry.values() if k == kind) + 1
    registry[key] = (kind, next_id)
    return registry[key]


def _format_subject(
    subject: InsuredSubject | None,
    registry: SubjectRegistry,
) -> tuple[str, tuple[int, int, int], str] | None:
    tag = _get_subject_tag(subject, registry)
    if tag is None:
        return None

    _, subject_id = tag

    if isinstance(subject, PersonDetails):
        text = (
            f"The insured individual is "
            f"**{subject.first_name} {subject.last_name}**, born in "
            f"**{subject.birth_place}** on **{subject.birth_date}**"
        )
        if subject.tax_code:
            text += f" (Tax Code: **{subject.tax_code}**)"
        return (
            f"COVERAGE TYPE 1 — PERSON #{subject_id}",
            _COLOR_PERSON,
            f"{text}.",
        )

    if isinstance(subject, BuildingDetails):
        addr = ", ".join(
            part for part in (subject.address, subject.postal_code, subject.city) if part
        )
        return (
            f"COVERAGE TYPE 2 — BUILDING #{subject_id}",
            _COLOR_BUILDING,
            f"The insured property is located at **{addr}**.",
        )

    if isinstance(subject, EventDetails):
        text = f'The insured event is **"{subject.event_name}"**'
        if subject.location:
            text += f", taking place in **{subject.location}**"
        if subject.event_date:
            text += f" on **{subject.event_date}**"
        return (
            f"COVERAGE TYPE 3 — EVENT #{subject_id}",
            _COLOR_EVENT,
            f"{text}.",
        )

    return None


def _extract_unique_subjects(
    policy: PolicyPdfRequest,
    registry: SubjectRegistry,
) -> list[tuple[str, tuple[int, int, int], str]]:
    cov = policy.coverage
    raw_subjects: list[InsuredSubject] = []
    if isinstance(cov, RangeCoverageResponse):
        if cov.insured_subject is not None:
            raw_subjects.append(cov.insured_subject)
    elif isinstance(cov, EsaCoverageResponse):
        for item in cov.items:
            if item.insured_subject is not None:
                raw_subjects.append(item.insured_subject)

    formatted = [_format_subject(s, registry) for s in raw_subjects]
    return list(dict.fromkeys(item for item in formatted if item is not None))


def _find_font(candidates: list[str]) -> str | None:
    for path in candidates:
        if Path(path).is_file():
            return path
    return None


class PolicyPDF(FPDF):
    """Custom FPDF subclass with Fin-Orbit header, footer, and Unicode glyph support."""

    def __init__(self, policy_type: str, status: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self._policy_type = policy_type.upper()
        self._status = status.upper()
        self._font_family = self._register_fonts()
        self.set_margins(14, 34, 14)
        self.set_auto_page_break(auto=True, margin=18)

    def _register_fonts(self) -> str:
        regular = _find_font(_DEJAVU_REGULAR_PATHS)
        bold = _find_font(_DEJAVU_BOLD_PATHS)
        italic = _find_font(_DEJAVU_ITALIC_PATHS)

        if regular and bold:
            self.add_font("DejaVu", "", regular)
            self.add_font("DejaVu", "B", bold)
            self.add_font("DejaVu", "I", italic or regular)

            return "DejaVu"

        return "Helvetica"

    @property
    def arrow(self) -> str:
        return "→" if self._font_family == "DejaVu" else "->"

    @property
    def bullet(self) -> str:
        return "•" if self._font_family == "DejaVu" else "-"

    def fmt_eur(self, amount: float) -> str:
        if self._font_family == "DejaVu":
            return f"{amount:,.2f} €"
        return f"EUR {amount:,.2f}"

    def header(self) -> None:
        self.set_fill_color(*_COLOR_DARK)
        self.rect(0, 0, 210, 26, style="F")

        self.set_fill_color(*_COLOR_ACCENT)
        self.rect(0, 26, 210, 1.2, style="F")

        self.set_xy(14, 6.5)
        self.set_font(self._font_family, "B", 14)
        self.set_text_color(255, 255, 255)
        self.cell(120, 7, "FIN-ORBIT  |  NEO Impact Insurance")

        self.set_xy(14, 14.5)
        self.set_font(self._font_family, "", 9)
        self.set_text_color(*_COLOR_BORDER)
        self.cell(120, 6, f"Certificate of Coverage  {self.bullet}  {self._policy_type} Plan")

        badge_w = 26
        badge_h = 7
        badge_x = 210 - 14 - badge_w
        badge_y = 9.5
        if self._status == "ACTIVE":
            self.set_fill_color(*_COLOR_ACTIVE_BG)
            self.set_text_color(*_COLOR_ACTIVE_FG)
        else:
            self.set_fill_color(*_COLOR_HEADER_BG)
            self.set_text_color(*_COLOR_SLATE)

        self.set_xy(badge_x, badge_y)
        self.set_font(self._font_family, "B", 8.5)
        self.cell(badge_w, badge_h, self._status, align="C", fill=True)

        self.set_text_color(*_COLOR_DARK)
        self.set_y(34)

    def footer(self) -> None:
        self.set_y(-14)
        self.set_draw_color(*_COLOR_BORDER)
        self.line(14, self.get_y() - 1, 196, self.get_y() - 1)
        self.set_font(self._font_family, "", 8)
        self.set_text_color(*_COLOR_MUTED)
        self.cell(
            0,
            8,
            f"Fin-Orbit Planetary Defense Insurance  {self.bullet}  Page {self.page_no()}/{{nb}}",
            align="C",
        )


def _section_title(pdf: PolicyPDF, title: str) -> None:
    pdf.ln(3)
    pdf.set_font(pdf._font_family, "B", 10.5)
    pdf.set_text_color(*_COLOR_DARK)
    pdf.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*_COLOR_ACCENT)
    pdf.set_line_width(0.4)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.set_line_width(0.2)
    pdf.ln(3)


def _resolve_activation_str(policy: PolicyPdfRequest) -> str:
    """Restituisce la data/ora di attivazione da starts_at o, in mancanza, da coverage_start_date."""
    starts_at = getattr(policy, "starts_at", None)
    if isinstance(starts_at, datetime):
        return starts_at.strftime("%Y-%m-%d %H:%M UTC")
    start_dt = datetime.combine(policy.coverage_start_date, time.min, tzinfo=timezone.utc)
    return start_dt.strftime("%Y-%m-%d %H:%M UTC")


def _get_active_coverage_types(policy: PolicyPdfRequest) -> list[int]:
    """Estrae in ordine i codici coverage_type (1, 2, 3) effettivamente presenti nella polizza."""
    cov = policy.coverage
    if isinstance(cov, RangeCoverageResponse):
        return [cov.coverage_type]
    if isinstance(cov, EsaCoverageResponse):
        seen: list[int] = []
        for item in cov.items:
            if item.coverage_type not in seen:
                seen.append(item.coverage_type)
        return sorted(seen)
    return []


def _draw_summary_card(pdf: PolicyPDF, policy: PolicyPdfRequest) -> None:
    """Card a 2 colonne: Plan Type e Coverage Type separati, senza Policy Status, Valid Until evidenziato."""
    start_y = pdf.get_y()
    card_h = 35
    pdf.set_fill_color(*_COLOR_LIGHT_BG)
    pdf.set_draw_color(*_COLOR_BORDER)
    pdf.rect(14, start_y, 182, card_h, style="DF")

    cov = policy.coverage
    if isinstance(cov, RangeCoverageResponse):
        cov_type_str = _COVERAGE_TYPE_LABELS.get(cov.coverage_type, str(cov.coverage_type))
        max_cov_str = pdf.fmt_eur(cov.coverage_amount)
    else:
        types = sorted({_COVERAGE_TYPE_LABELS.get(i.coverage_type, str(i.coverage_type)) for i in cov.items})
        cov_type_str = ", ".join(types) if types else "-"
        total_insured = sum(i.coverage_amount for i in cov.items)
        max_cov_str = pdf.fmt_eur(total_insured)

    period_str = f"{policy.coverage_start_date}  {pdf.arrow}  {policy.coverage_end_date}"
    subscribed_str = policy.created_at.strftime("%Y-%m-%d %H:%M UTC")
    active_from_str = _resolve_activation_str(policy)
    expires_str = policy.expires_at.strftime("%Y-%m-%d %H:%M UTC")

    # Colonna Sinistra (4 righe: Plan Type e Coverage Type separati)
    left_rows = [
        ("Plan Type:", policy.policy_type.upper()),
        ("Coverage Type:", cov_type_str),
        ("Coverage Window:", period_str),
        ("Max Insured Sum:", max_cov_str),
    ]
    # Colonna Destra (4 righe: senza Status, con Total Premium e Valid Until evidenziato)
    right_rows = [
        ("Subscribed On:", subscribed_str),
        ("Active From:", active_from_str),
        ("Valid Until:", expires_str),
        ("Total Premium:", pdf.fmt_eur(policy.total_premium)),
    ]

    for idx in range(4):
        y = start_y + 3.0 + idx * 7.5

        # Colonna Sinistra
        lbl_l, val_l = left_rows[idx]
        pdf.set_xy(18, y)
        pdf.set_font(pdf._font_family, "B", 8.5)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(34, 6, lbl_l)

        pdf.set_font(pdf._font_family, "B" if idx == 0 else "", 9)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(56, 6, val_l)

        # Colonna Destra
        lbl_r, val_r = right_rows[idx]
        pdf.set_xy(110, y)
        pdf.set_font(pdf._font_family, "B", 8.5)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(30, 6, lbl_r)

        if idx == 1:  # Active From (verde)
            pdf.set_font(pdf._font_family, "B", 9)
            pdf.set_text_color(*_COLOR_ACTIVE_FG)
        elif idx == 2:  # Valid Until (ambra/ruggine)
            pdf.set_font(pdf._font_family, "B", 9)
            pdf.set_text_color(*_COLOR_EXPIRY)
        elif idx == 3:  # Total Premium (accento blu-petrolio)
            pdf.set_font(pdf._font_family, "B", 9.5)
            pdf.set_text_color(*_COLOR_ACCENT)
        else:
            pdf.set_font(pdf._font_family, "", 9)
            pdf.set_text_color(*_COLOR_DARK)

        pdf.cell(52, 6, val_r)

    pdf.set_y(start_y + card_h + 4)


def _draw_policy_description(
    pdf: PolicyPDF,
    policy: PolicyPdfRequest,
    registry: SubjectRegistry,
) -> None:
    """Paragrafi descrittivi tra Overview e Tabella + elenco puntato delle garanzie attive."""
    _section_title(pdf, "Policy Description & Coverage Summary")

    active_from_str = _resolve_activation_str(policy)
    expires_str = policy.expires_at.strftime("%Y-%m-%d %H:%M UTC")
    premium_str = pdf.fmt_eur(policy.total_premium)
    plan_key = policy.policy_type.lower()

    if plan_key == "range":
        plan_desc = (
            "You have subscribed to a RANGE Plan policy, which provides broad protection "
            "against all Near-Earth Objects (tracked by NASA and ESA) predicted to have close "
            "approaches or potential impact events within the selected date interval."
        )
    else:
        plan_desc = (
            "You have subscribed to an ESA Risk Plan policy, which provides targeted protection "
            "for the specific Near-Earth Objects monitored by the European Space Agency (ESA) "
            "selected in your schedule, according to their exact Virtual Impactor Maximum (VI Max) or cumulative risk profile."
        )

    intro_paragraphs = [
        (
            f"This certificate confirms the subscription of your Fin-Orbit NEO Impact Insurance policy. "
            f"Coverage officially begins on {active_from_str} and terminates on {expires_str}. "
            f"The single lump-sum premium of {premium_str} has been settled in full and guarantees "
            f"continuous insurance protection for the entire duration stated in this policy."
        ),
        plan_desc,
    ]

    pdf.set_font(pdf._font_family, "", 8.5)
    pdf.set_text_color(*_COLOR_SLATE)
    for para in intro_paragraphs:
        pdf.set_x(14)
        pdf.multi_cell(182, 4.5, para, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)

    subjects = _extract_unique_subjects(policy, registry)
    if subjects:
        pdf.set_x(14)
        pdf.set_font(pdf._font_family, "B", 8.5)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(0, 5.5, "Insured Subjects:", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)

        for cov_label, accent_color, subj_text in subjects:
            pdf.set_font(pdf._font_family, "", 8.5)
            lines = pdf.multi_cell(
                172,
                4.5,
                subj_text,
                markdown=True,
                dry_run=True,
                output="LINES",
            )
            box_h = 3.0 + 4.0 + len(lines) * 4.5 + 2.5

            if pdf.get_y() + box_h > pdf.page_break_trigger:
                pdf.add_page()

            box_y = pdf.get_y()
            pdf.set_fill_color(*_COLOR_LIGHT_BG)
            pdf.set_draw_color(*_COLOR_BORDER)
            pdf.rect(14, box_y, 182, box_h, style="DF")

            # Barra verticale sinistra colorata per tipo di copertura
            pdf.set_fill_color(*accent_color)
            pdf.rect(14, box_y, 2.2, box_h, style="F")

            # Riga 1: etichetta tipo copertura (colore dedicato, peso normale)
            pdf.set_xy(19, box_y + 2.5)
            pdf.set_font(pdf._font_family, "", 7.5)
            pdf.set_text_color(*accent_color)
            pdf.cell(172, 4.0, cov_label, new_x="LMARGIN", new_y="NEXT")

            # Riga 2: testo con soli dati del soggetto in grassetto
            pdf.set_x(19)
            pdf.set_font(pdf._font_family, "", 8.5)
            pdf.set_text_color(*_COLOR_SLATE)
            pdf.multi_cell(
                172,
                4.5,
                subj_text,
                markdown=True,
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.set_y(box_y + box_h + 2.0)

        pdf.ln(1)

    # Elenco puntato per le garanzie effettivamente scelte (Person / Building / Event)
    active_types = _get_active_coverage_types(policy)
    if active_types:
        pdf.set_x(14)
        pdf.set_font(pdf._font_family, "B", 8.5)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(0, 5.5, "Selected Coverage Guarantees:", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.5)

        for cov_type in active_types:
            if cov_type not in _COVERAGE_TYPE_SUMMARIES:
                continue
            label, desc = _COVERAGE_TYPE_SUMMARIES[cov_type]

            if pdf.get_y() + 12 > pdf.page_break_trigger:
                pdf.add_page()

            pdf.set_x(18)
            pdf.set_font(pdf._font_family, "B", 8.3)
            pdf.set_text_color(*_COVERAGE_COLORS.get(cov_type, _COLOR_ACCENT))
            pdf.cell(24, 4.5, f"{pdf.bullet} {label}:")

            pdf.set_font(pdf._font_family, "", 8.3)
            pdf.set_text_color(*_COLOR_SLATE)
            pdf.multi_cell(154, 4.5, desc, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)

    pdf.ln(2)


def _build_asteroid_rows(
    pdf: PolicyPDF,
    policy: PolicyPdfRequest,
    registry: SubjectRegistry,
) -> list[dict[str, str]]:
    """Normalizza gli asteroidi (ESA o Range NASA+ESA) su due righe per evitare tagli."""
    rows: list[dict[str, str]] = []
    cov = policy.coverage

    if isinstance(cov, EsaCoverageResponse):
        for item in cov.items:
            obj = item.object
            has_distinct_name = obj.name and obj.name != obj.designation
            asteroid_main = obj.name if has_distinct_name else obj.designation
            asteroid_sub = f"Designation: {obj.designation} (ESA NEO)" if has_distinct_name else "ESA NEO"

            tag = _get_subject_tag(item.insured_subject, registry)
            cov_label = (
                f"{tag[0]} #{tag[1]}"
                if tag
                else _COVERAGE_TYPE_LABELS.get(item.coverage_type, str(item.coverage_type))
            )
            window_main = f"{item.coverage_start_date} {pdf.arrow} {item.coverage_end_date}"
            window_sub = f"Max impact at: {obj.vi_max_at.strftime('%Y-%m-%d %H:%M UTC')}"

            rows.append(
                {
                    "asteroid_main": asteroid_main,
                    "asteroid_sub": asteroid_sub,
                    "plan_main": f"ESA {pdf.bullet} {item.insurance_type.upper()}",
                    "plan_sub": f"Cover: {cov_label}",
                    "window_main": window_main,
                    "window_sub": window_sub,
                    "insured": pdf.fmt_eur(item.coverage_amount),
                    "premium": pdf.fmt_eur(item.premium),
                }
            )

    elif isinstance(cov, RangeCoverageResponse):
        tag = _get_subject_tag(cov.insured_subject, registry)
        cov_label = (
            f"{tag[0]} #{tag[1]}"
            if tag
            else _COVERAGE_TYPE_LABELS.get(cov.coverage_type, str(cov.coverage_type))
        )
        insured_str = pdf.fmt_eur(cov.coverage_amount)

        for item in cov.nasa_items:
            obj = item.object
            approach_str = obj.close_approach_at.strftime("%Y-%m-%d %H:%M UTC")
            dist_str = (
                f"Miss dist: {obj.miss_distance_lunar:.1f} LD"
                if obj.miss_distance_lunar is not None
                else "Near-Earth object"
            )
            rows.append(
                {
                    "asteroid_main": obj.name,
                    "asteroid_sub": "NASA NEO",
                    "plan_main": f"NASA {pdf.bullet} RANGE",
                    "plan_sub": f"Cover: {cov_label}",
                    "window_main": approach_str,
                    "window_sub": dist_str,
                    "insured": insured_str,
                    "premium": pdf.fmt_eur(item.premium),
                }
            )

        for item in cov.esa_items:
            obj = item.object
            has_distinct_name = obj.name and obj.name != obj.designation
            asteroid_main = obj.name if has_distinct_name else obj.designation
            asteroid_sub = f"Designation: {obj.designation}" if has_distinct_name else "ESA NEO"
            vi_str = obj.vi_max_at.strftime("%Y-%m-%d %H:%M UTC")

            rows.append(
                {
                    "asteroid_main": asteroid_main,
                    "asteroid_sub": asteroid_sub,
                    "plan_main": f"ESA {pdf.bullet} {item.insurance_type.upper()}",
                    "plan_sub": f"Cover: {cov_label}",
                    "window_main": f"Max impact at: {vi_str}",
                    "window_sub": f"Years: {obj.years_range}",
                    "insured": insured_str,
                    "premium": pdf.fmt_eur(item.premium),
                }
            )

    return rows


def _draw_cost_breakdown_table(
    pdf: PolicyPDF,
    policy: PolicyPdfRequest,
    registry: SubjectRegistry,
) -> None:
    """Disegna la tabella riassuntiva dei costi con righe a doppia linea."""
    rows = _build_asteroid_rows(pdf, policy, registry)
    _section_title(pdf, f"Covered Objects & Cost Breakdown ({len(rows)} object(s))")

    col_widths = [8, 42, 30, 52, 25, 25]
    headers = ["#", "Asteroid", "Plan / Source", "Event / Window", "Insured", "Premium"]
    aligns = ["C", "L", "L", "L", "R", "R"]

    def draw_table_header() -> None:
        pdf.set_fill_color(*_COLOR_DARK)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(pdf._font_family, "B", 8)
        for w, title, align in zip(col_widths, headers, aligns):
            pdf.cell(w, 7.5, f" {title} ", border=0, align=align, fill=True)
        pdf.ln()

    draw_table_header()

    row_h = 11.5
    for idx, row in enumerate(rows, start=1):
        if pdf.get_y() + row_h > pdf.page_break_trigger:
            pdf.add_page()
            draw_table_header()

        row_y = pdf.get_y()
        bg_color = _COLOR_LIGHT_BG if idx % 2 == 0 else (255, 255, 255)

        pdf.set_fill_color(*bg_color)
        pdf.set_draw_color(*_COLOR_BORDER)
        pdf.rect(14, row_y, sum(col_widths), row_h, style="F")
        pdf.line(14, row_y + row_h, 196, row_y + row_h)

        x_positions = [14 + sum(col_widths[:i]) for i in range(len(col_widths))]

        # Col 0: #
        pdf.set_xy(x_positions[0], row_y)
        pdf.set_font(pdf._font_family, "B", 8)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(col_widths[0], row_h, str(idx), align="C")

        # Col 1: Asteroid
        pdf.set_xy(x_positions[1] + 1.5, row_y + 1.5)
        pdf.set_font(pdf._font_family, "B", 8)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(col_widths[1] - 3, 4.2, row["asteroid_main"])
        pdf.set_xy(x_positions[1] + 1.5, row_y + 6)
        pdf.set_font(pdf._font_family, "", 7.2)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(col_widths[1] - 3, 4, row["asteroid_sub"])

        # Col 2: Plan / Source
        pdf.set_xy(x_positions[2] + 1.5, row_y + 1.5)
        pdf.set_font(pdf._font_family, "", 7.8)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(col_widths[2] - 3, 4.2, row["plan_main"])
        pdf.set_xy(x_positions[2] + 1.5, row_y + 6)
        pdf.set_font(pdf._font_family, "", 7.2)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(col_widths[2] - 3, 4, row["plan_sub"])

        # Col 3: Event / Window
        pdf.set_xy(x_positions[3] + 1.5, row_y + 1.5)
        pdf.set_font(pdf._font_family, "", 7.8)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(col_widths[3] - 3, 4.2, row["window_main"])
        pdf.set_xy(x_positions[3] + 1.5, row_y + 6)
        pdf.set_font(pdf._font_family, "", 7.2)
        pdf.set_text_color(*_COLOR_MUTED)
        pdf.cell(col_widths[3] - 3, 4, row["window_sub"])

        # Col 4: Insured
        pdf.set_xy(x_positions[4], row_y)
        pdf.set_font(pdf._font_family, "", 8)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(col_widths[4] - 1.5, row_h, row["insured"], align="R")

        # Col 5: Premium
        pdf.set_xy(x_positions[5], row_y)
        pdf.set_font(pdf._font_family, "B", 8.2)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(col_widths[5] - 1.5, row_h, row["premium"], align="R")

        pdf.set_y(row_y + row_h)

    if pdf.get_y() + 9 > pdf.page_break_trigger:
        pdf.add_page()

    pdf.ln(1)
    label_span = sum(col_widths[:-1])
    price_col_w = col_widths[-1]

    pdf.set_fill_color(*_COLOR_HEADER_BG)
    pdf.set_draw_color(*_COLOR_DARK)
    pdf.set_font(pdf._font_family, "B", 9)
    pdf.set_text_color(*_COLOR_DARK)
    pdf.cell(label_span, 8.5, "TOTAL PREMIUM  ", border="TB", align="R", fill=True)

    pdf.set_text_color(*_COLOR_ACCENT)
    pdf.set_font(pdf._font_family, "B", 9.5)
    pdf.cell(price_col_w, 8.5, f"{pdf.fmt_eur(policy.total_premium)} ", border="TB", align="R", fill=True)
    pdf.ln(8)


def _draw_terms_and_conditions(pdf: PolicyPDF, policy: PolicyPdfRequest) -> None:
    """Stampa i Termini e Condizioni collegati al piano (ESA/Range) e alle coperture attive."""
    _section_title(pdf, "Terms & Conditions")

    blocks: list[tuple[str, str]] = []

    plan_key = policy.policy_type.lower()
    if plan_key in _POLICY_PLAN_TERMS:
        blocks.append(_POLICY_PLAN_TERMS[plan_key])

    for cov_type in _get_active_coverage_types(policy):
        if cov_type in _COVERAGE_TYPE_TERMS:
            blocks.append(_COVERAGE_TYPE_TERMS[cov_type])

    blocks.append(("General Provisions", _GENERAL_TERMS_TEXT))

    for title, body_text in blocks:
        if pdf.get_y() + 18 > pdf.page_break_trigger:
            pdf.add_page()

        pdf.set_x(14)
        pdf.set_font(pdf._font_family, "B", 8.5)
        pdf.set_text_color(*_COLOR_DARK)
        pdf.cell(0, 5.5, f"{pdf.bullet}  {title}", new_x="LMARGIN", new_y="NEXT")

        # Suddivide solo sui veri paragrafi (doppio a capo) evitando di spezzare le righe
        paragraphs = [p.strip() for p in body_text.split("\n\n") if p.strip()]
        pdf.set_font(pdf._font_family, "", 8)
        pdf.set_text_color(*_COLOR_SLATE)

        for para in paragraphs:
            clean_para = " ".join(para.splitlines())
            pdf.set_x(18)
            pdf.multi_cell(178, 4.2, clean_para, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)

        pdf.ln(1.5)


def generate_policy_pdf(policy: PolicyPdfRequest) -> bytes:
    """Render a complete PDF certificate for the given policy and return raw bytes."""
    pdf = PolicyPDF(policy_type=policy.policy_type, status=policy.status)
    pdf.alias_nb_pages()
    pdf.add_page()

    registry: SubjectRegistry = {}

    # 1. Card riepilogativa (Plan Type e Coverage Type separati, Valid Until colorato)
    _section_title(pdf, "Policy Overview")
    _draw_summary_card(pdf, policy)

    # 2. Descrizione della polizza + elenco puntato delle garanzie selezionate
    _draw_policy_description(pdf, policy, registry)

    # 3. Tabella dettagliata asteroidi + colonna prezzi + totale
    _draw_cost_breakdown_table(pdf, policy, registry)

    # 4. Termini e condizioni puliti e senza a capo spezzati
    _draw_terms_and_conditions(pdf, policy)

    return bytes(pdf.output())