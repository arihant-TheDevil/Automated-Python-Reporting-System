# src/pdf_generator.py
# Build branded PDF with KPI tables + charts
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
import os

def create_pdf_report(kpis: dict, chart_paths: list, output_path: str):
    """Generate branded PDF report with KPIs and charts."""
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1  # Center
    )

    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=18,
        spaceAfter=20
    )

    story = []

    # Title
    story.append(Paragraph("Weekly Sales Report", title_style))
    story.append(Paragraph(f"Week: {kpis['week_label']}", subtitle_style))
    story.append(Spacer(1, 0.5*inch))

    # KPI Table
    kpi_data = [
        ["Metric", "Value"],
        ["Total Sales", f"${kpis['total_sales']:,.2f}"],
        ["Total Profit", f"${kpis['total_profit']:,.2f}"],
        ["Total Orders", f"{kpis['total_orders']:,}"],
        ["Average Order Value", f"${kpis['avg_order_value']:,.2f}"],
        ["Profit Margin", f"{kpis['profit_margin']:.1f}%"],
        ["Loss Percentage", f"{kpis['loss_percentage']:.1f}%"],
    ]

    kpi_table = Table(kpi_data, colWidths=[2*inch, 2*inch])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.5*inch))

    # Sales by Category
    story.append(Paragraph("Sales by Category", subtitle_style))
    if 'sales_by_category.png' in [os.path.basename(p) for p in chart_paths]:
        chart_path = next(p for p in chart_paths if os.path.basename(p) == 'sales_by_category.png')
        story.append(Image(chart_path, width=6*inch, height=4*inch))
    story.append(Spacer(1, 0.3*inch))

    # Profit by Region
    story.append(Paragraph("Profit by Region", subtitle_style))
    if 'profit_by_region.png' in [os.path.basename(p) for p in chart_paths]:
        chart_path = next(p for p in chart_paths if os.path.basename(p) == 'profit_by_region.png')
        story.append(Image(chart_path, width=6*inch, height=4*inch))
    story.append(Spacer(1, 0.3*inch))

    # Sales Trend
    story.append(Paragraph("Daily Sales Trend", subtitle_style))
    if 'sales_trend.png' in [os.path.basename(p) for p in chart_paths]:
        chart_path = next(p for p in chart_paths if os.path.basename(p) == 'sales_trend.png')
        story.append(Image(chart_path, width=6*inch, height=4*inch))
    story.append(Spacer(1, 0.3*inch))

    # Segment Distribution
    story.append(Paragraph("Sales Distribution by Segment", subtitle_style))
    if 'segment_pie.png' in [os.path.basename(p) for p in chart_paths]:
        chart_path = next(p for p in chart_paths if os.path.basename(p) == 'segment_pie.png')
        story.append(Image(chart_path, width=5*inch, height=5*inch))

    # Build PDF
    doc.build(story)
    print(f"PDF report saved to: {output_path}")

if __name__ == '__main__':
    from ingest import ingest_data
    from charts import generate_all_charts
    import glob

    df, kpis = ingest_data()
    generate_all_charts(df)

    chart_paths = glob.glob('outputs/charts/*.png')
    output_path = f"outputs/reports/weekly_report_{kpis['week_label']}.pdf"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    create_pdf_report(kpis, chart_paths, output_path)