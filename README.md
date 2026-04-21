# Automated Python Reporting System

This system automatically generates weekly sales reports, creates Excel and PDF outputs with charts, and emails them to recipients.

## Features

- Synthetic data generation for sales data
- KPI calculation and data ingestion
- Multi-sheet Excel report generation
- Branded PDF reports with embedded charts
- Automated email dispatch
- Scheduled execution

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Configure email settings in `src/email_sender.py`
3. Run the scheduler: `python src/scheduler.py`

## Structure

- `src/`: Source code modules
- `data/`: Data storage (raw and weekly CSVs)
- `outputs/`: Generated reports and charts