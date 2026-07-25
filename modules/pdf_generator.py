"""
modules/pdf_generator.py
=========================
Génération de rapports PDF à partir des données saisies dans un calculateur.

Ce module est volontairement générique : `generate_pv_report()` produit un
rapport structuré à partir du dictionnaire de données du calculateur
photovoltaïque. Les VALEURS DE CALCUL ne sont pas encore produites (elles
seront ajoutées avec le moteur de calcul) : pour l'instant, le rapport
reprend les données saisies par l'utilisateur, ce qui valide déjà toute la
chaîne export -> fichier téléchargeable.
"""

from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from config import APP_NAME


def _styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ETHTitle",
            fontSize=18,
            leading=22,
            textColor=colors.HexColor("#2563EB"),
            spaceAfter=10,
        )
    )
    styles.add(
        ParagraphStyle(
            name="ETHSection",
            fontSize=13,
            leading=16,
            textColor=colors.HexColor("#0F172A"),
            spaceBefore=14,
            spaceAfter=6,
        )
    )
    return styles


def _dict_to_table(data: dict) -> Table:
    """Convertit un dictionnaire section -> lignes de tableau ReportLab."""
    rows = [["Paramètre", "Valeur"]]
    for key, value in data.items():
        if value in (None, ""):
            value = "—"
        rows.append([str(key), str(value)])

    table = Table(rows, colWidths=[8 * cm, 8 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def generate_pv_report(project_name: str, sections: dict) -> BytesIO:
    """
    Génère un rapport PDF pour le calculateur photovoltaïque.

    sections : dict de la forme {"Informations générales": {...}, "Charges": {...}, ...}
    Retourne un buffer BytesIO prêt à être proposé au téléchargement via st.download_button.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )
    styles = _styles()
    story = []

    story.append(Paragraph(APP_NAME, styles["ETHTitle"]))
    story.append(Paragraph(f"Rapport — Dimensionnement photovoltaïque", styles["Heading2"]))
    story.append(Paragraph(f"Projet : {project_name}", styles["Normal"]))
    story.append(
        Paragraph(
            f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            styles["Normal"],
        )
    )
    story.append(Spacer(1, 0.5 * cm))
    story.append(
        Paragraph(
            "<i>Note : les valeurs de dimensionnement (calculs) seront intégrées "
            "dans une prochaine version. Ce rapport reprend actuellement les "
            "données saisies par l'utilisateur.</i>",
            styles["Normal"],
        )
    )

    for section_title, data in sections.items():
        if not data:
            continue
        story.append(Paragraph(section_title, styles["ETHSection"]))
        story.append(_dict_to_table(data))
        story.append(Spacer(1, 0.3 * cm))

    doc.build(story)
    buffer.seek(0)
    return buffer
