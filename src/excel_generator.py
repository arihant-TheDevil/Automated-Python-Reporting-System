# src/excel_generator.py
# Build formatted multi-sheet Excel workbook
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os

def format_worksheet(ws, df: pd.DataFrame, title: str):
    """Format a worksheet with data and styling."""
    # Title
    ws['A1'] = title
    ws['A1'].font = Font(size=16, bold=True)
    ws.merge_cells('A1:F1')

    # Headers
    for col_num, column_title in enumerate(df.columns, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.value = column_title.replace('_', ' ').title()
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    # Data
    for r, row in enumerate(df.itertuples(index=False), 4):
        for c, value in enumerate(row, 1):
            cell = ws.cell(row=r, column=c)
            cell.value = value
            if isinstance(value, (int, float)):
                cell.alignment = Alignment(horizontal="right")
            else:
                cell.alignment = Alignment(horizontal="left")

    # Auto-adjust column widths
    for col_num, column in enumerate(df.columns, 1):
        column_letter = get_column_letter(col_num)
        max_length = max(len(str(cell.value or "")) for cell in ws[column_letter])
        adjusted_width = min(max_length + 2, 30)  # Cap at 30
        ws.column_dimensions[column_letter].width = adjusted_width

    # Borders
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                        top=Side(style='thin'), bottom=Side(style='thin'))
    for row in ws.iter_rows(min_row=3, max_row=ws.max_row, min_col=1, max_col=len(df.columns)):
        for cell in row:
            cell.border = thin_border

def create_summary_sheet(wb, kpis: dict):
    """Create a summary sheet with KPIs."""
    ws = wb.create_sheet("Summary")

    # Title
    ws['A1'] = "Weekly Sales Report Summary"
    ws['A1'].font = Font(size=18, bold=True)
    ws.merge_cells('A1:D1')

    # KPIs
    kpi_data = [
        ("Total Sales", f"${kpis['total_sales']:,.2f}"),
        ("Total Profit", f"${kpis['total_profit']:,.2f}"),
        ("Total Orders", f"{kpis['total_orders']:,}"),
        ("Average Order Value", f"${kpis['avg_order_value']:,.2f}"),
        ("Profit Margin", f"{kpis['profit_margin']:.1f}%"),
        ("Loss Percentage", f"{kpis['loss_percentage']:.1f}%"),
    ]

    for i, (label, value) in enumerate(kpi_data, 3):
        ws.cell(row=i, column=1).value = label
        ws.cell(row=i, column=1).font = Font(bold=True)
        ws.cell(row=i, column=2).value = value

    # Auto-adjust
    for col in [1, 2]:
        ws.column_dimensions[get_column_letter(col)].width = 25

def generate_excel_report(df: pd.DataFrame, kpis: dict, output_path: str):
    """Generate multi-sheet Excel report."""
    wb = Workbook()

    # Remove default sheet
    wb.remove(wb.active)

    # Summary sheet
    create_summary_sheet(wb, kpis)

    # Data sheet
    ws_data = wb.create_sheet("Raw Data")
    format_worksheet(ws_data, df, "Weekly Sales Data")

    # Pivot: Sales by Category
    sales_cat = df.groupby('category').agg({'sales': 'sum', 'profit': 'sum', 'quantity': 'sum'}).reset_index()
    ws_cat = wb.create_sheet("Sales by Category")
    format_worksheet(ws_cat, sales_cat, "Sales Performance by Category")

    # Pivot: Sales by Region
    sales_region = df.groupby('region').agg({'sales': 'sum', 'profit': 'sum'}).reset_index()
    ws_region = wb.create_sheet("Sales by Region")
    format_worksheet(ws_region, sales_region, "Sales Performance by Region")

    # Save
    wb.save(output_path)
    print(f"Excel report saved to: {output_path}")

if __name__ == '__main__':
    from ingest import ingest_data
    df, kpis = ingest_data()
    output_path = f"outputs/reports/weekly_report_{kpis['week_label']}.xlsx"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    generate_excel_report(df, kpis, output_path)