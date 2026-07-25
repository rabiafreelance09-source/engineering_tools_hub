"""
modules/excel_generator.py
============================
Génération d'exports Excel (.xlsx) à partir des données d'un calculateur,
via OpenPyXL. Comme pour le module PDF, seules les données saisies sont
exportées pour l'instant (le moteur de calcul viendra alimenter des
colonnes "Résultat" supplémentaires plus tard).
"""

from io import BytesIO
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from config import APP_NAME

HEADER_FILL = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(bold=True, size=14, color="2563EB")


def generate_pv_excel(project_name: str, sections: dict) -> BytesIO:
    """
    Génère un classeur Excel pour le calculateur photovoltaïque.

    sections : dict de la forme {"Informations générales": {...}, "Charges": {...}, ...}
    Chaque section devient une feuille du classeur.
    Retourne un buffer BytesIO prêt à être proposé au téléchargement.
    """
    wb = Workbook()
    wb.remove(wb.active)  # on retire la feuille par défaut vide

    # Feuille de garde
    cover = wb.create_sheet("Résumé")
    cover["A1"] = APP_NAME
    cover["A1"].font = TITLE_FONT
    cover["A2"] = "Dimensionnement photovoltaïque"
    cover["A2"].font = Font(bold=True, size=12)
    cover["A3"] = f"Projet : {project_name}"
    cover["A4"] = f"Généré le : {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    cover["A6"] = (
        "Note : les valeurs de dimensionnement (calculs) seront intégrées "
        "dans une prochaine version de l'outil."
    )
    cover.column_dimensions["A"].width = 60

    for section_title, data in sections.items():
        if not data:
            continue
        sheet_name = section_title[:31]  # limite Excel : 31 caractères
        ws = wb.create_sheet(sheet_name)

        ws["A1"] = "Paramètre"
        ws["B1"] = "Valeur"
        for cell in ("A1", "B1"):
            ws[cell].fill = HEADER_FILL
            ws[cell].font = HEADER_FONT
            ws[cell].alignment = Alignment(horizontal="center")

        row = 2
        for key, value in data.items():
            ws.cell(row=row, column=1, value=str(key))
            ws.cell(row=row, column=2, value=value if value not in (None, "") else "—")
            row += 1

        ws.column_dimensions[get_column_letter(1)].width = 35
        ws.column_dimensions[get_column_letter(2)].width = 25

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
