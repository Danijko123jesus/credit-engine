import io
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


COLOR_APROBADO = colors.HexColor("#22c55e")
COLOR_REVISION = colors.HexColor("#f59e0b")
COLOR_RECHAZADO = colors.HexColor("#ef4444")


def get_color_for_decision(decision: str):
    return {
        "APROBADO": COLOR_APROBADO,
        "REVISIÓN": COLOR_REVISION,
        "RECHAZADO": COLOR_RECHAZADO,
    }.get(decision, colors.grey)


def generate_pdf(decision_data: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=22,
        spaceAfter=6,
        textColor=colors.HexColor("#1e3a5f"),
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        spaceAfter=20,
        textColor=colors.grey,
        alignment=TA_CENTER,
    )
    section_style = ParagraphStyle(
        "Section",
        parent=styles["Heading2"],
        fontSize=14,
        spaceBefore=16,
        spaceAfter=8,
        textColor=colors.HexColor("#1e3a5f"),
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        spaceAfter=6,
        leading=14,
    )
    decision_style = ParagraphStyle(
        "Decision",
        parent=styles["Normal"],
        fontSize=18,
        spaceBefore=10,
        spaceAfter=10,
        alignment=TA_CENTER,
        textColor=colors.white,
        backColor=get_color_for_decision(decision_data["decision"]),
        borderPadding=10,
    )

    elements.append(Paragraph("Motor de Decisión Crediticia", title_style))
    elements.append(Paragraph("Reporte de Evaluación - PYME", subtitle_style))

    decision_color = get_color_for_decision(decision_data["decision"])
    elements.append(
        Paragraph(
            f"{decision_data['decision']} — Score: {decision_data['total']}/{decision_data['max_score']}",
            decision_style,
        )
    )
    elements.append(Spacer(1, 0.2 * inch))

    data = decision_data.get("data", {})
    elements.append(Paragraph("Datos del Solicitante", section_style))
    info_data = [
        ["Empresa", data.get("company_name", "N/A")],
        ["RFC", data.get("rfc", "N/A")],
        ["Industria", data.get("industry", "N/A")],
        ["Años operando", str(data.get("years_in_operation", "N/A"))],
        [
            "Monto solicitado",
            f"${data.get('loan_amount', 0):,.2f}",
        ],
        ["Plazo", f"{data.get('loan_term_months', 'N/A')} meses"],
    ]
    t = Table(info_data, colWidths=[2.2 * inch, 3.8 * inch])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(t)
    elements.append(Spacer(1, 0.2 * inch))

    ratios = decision_data.get("ratios", {})
    elements.append(Paragraph("Ratios Financieros", section_style))
    ratio_data = [
        ["Indicador", "Valor", "Evaluación"],
        [
            "Liquidez",
            str(ratios.get("liquidity_ratio", "N/A")),
            "≥ 2.0: Saludable" if (ratios.get("liquidity_ratio") or 0) >= 2.0 else "< 2.0: Observar",
        ],
        [
            "Endeudamiento",
            str(ratios.get("debt_ratio", "N/A")),
            "≤ 0.5: Bajo" if (ratios.get("debt_ratio") or 0) <= 0.5 else "> 0.5: Alto",
        ],
        [
            "Rentabilidad",
            f"{ratios.get('profitability_ratio', 'N/A')}%",
            "Positiva" if (ratios.get("profitability_ratio") or 0) > 0 else "Negativa",
        ],
        [
            "Cobertura",
            str(ratios.get("coverage_ratio", "N/A")),
            "≥ 2.0: Adecuada" if (ratios.get("coverage_ratio") or 0) >= 2.0 else "< 2.0: Riesgo",
        ],
    ]
    t2 = Table(ratio_data, colWidths=[2 * inch, 1.5 * inch, 2.5 * inch])
    t2.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (1, 0), (1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(t2)
    elements.append(Spacer(1, 0.2 * inch))

    scores = decision_data.get("scores", {})
    elements.append(Paragraph("Desglose de Puntuación", section_style))
    score_data = [["Componente", "Puntaje", "Peso Máximo"]]
    for key, val in scores.items():
        weight_map = {
            "liquidity": 20, "debt": 15, "profitability": 20,
            "coverage": 15, "leverage": 10, "credit_history": 10,
            "stability": 5, "industry": 5,
        }
        score_data.append([key.capitalize(), str(val), str(weight_map.get(key, "?"))])
    score_data.append(["Total", str(decision_data["total"]), str(decision_data["max_score"])])

    t3 = Table(score_data, colWidths=[2.5 * inch, 1.5 * inch, 1.5 * inch])
    t3.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -2), colors.HexColor("#f8fafc")),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e2e8f0")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(t3)
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("Explicación de la Decisión", section_style))
    explanation = decision_data.get("explanation", "No disponible.")
    for paragraph in explanation.split("\n"):
        if paragraph.strip():
            elements.append(Paragraph(paragraph, body_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
