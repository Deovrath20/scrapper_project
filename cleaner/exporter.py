"""
Excel export — applies professional formatting to the cleaned DataFrame.
"""

import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


# ── Style constants ──
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=12)
HEADER_FILL = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)
DATA_FONT = Font(name="Calibri", size=11)
DATA_ALIGN = Alignment(vertical="center", wrap_text=True)
CENTER_ALIGN = Alignment(horizontal="center", vertical="center")

LIGHT_FILL = PatternFill(start_color="D6E4F0", end_color="D6E4F0", fill_type="solid")
WHITE_FILL = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

GREEN_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
GREEN_FONT = Font(name="Calibri", size=11, bold=True, color="006100")
YELLOW_FILL = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
YELLOW_FONT = Font(name="Calibri", size=11, bold=True, color="9C6500")
RED_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
RED_FONT = Font(name="Calibri", size=11, bold=True, color="9C0006")

COLUMN_WIDTHS = {
    "A": 6, "B": 45, "C": 18, "D": 9, "E": 10,
    "F": 18, "G": 70, "H": 16, "I": 10,
}
CENTER_COLS = [1, 3, 4, 5, 6, 8, 9]  # 1-based column indices


def export_to_excel(df, output_path):
    """Write a DataFrame to a professionally formatted .xlsx file."""
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Venues")
        ws = writer.sheets["Venues"]

        # Header row
        for cell in ws[1]:
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = HEADER_ALIGN
            cell.border = THIN_BORDER

        # Data rows — alternating colors
        for row_idx, row in enumerate(
            ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column),
            start=2,
        ):
            fill = LIGHT_FILL if row_idx % 2 == 0 else WHITE_FILL
            for cell in row:
                cell.font = DATA_FONT
                cell.border = THIN_BORDER
                cell.fill = fill
                cell.alignment = DATA_ALIGN

        # Center-align specific columns
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for ci in CENTER_COLS:
                row[ci - 1].alignment = CENTER_ALIGN

        # Column widths
        for col_letter, width in COLUMN_WIDTHS.items():
            ws.column_dimensions[col_letter].width = width

        # Freeze header & auto-filter
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        # Rating formatting
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=4, max_col=4):
            for cell in row:
                cell.number_format = "0.0"
                if cell.value is None:
                    continue
                try:
                    val = float(cell.value)
                except (ValueError, TypeError):
                    continue
                if val >= 4.5:
                    cell.fill, cell.font = GREEN_FILL, GREEN_FONT
                elif val >= 4.0:
                    cell.fill, cell.font = YELLOW_FILL, YELLOW_FONT
                else:
                    cell.fill, cell.font = RED_FILL, RED_FONT
