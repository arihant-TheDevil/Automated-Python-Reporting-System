# src/scheduler.py
# Orchestrate all modules on a daily/weekly cron
import schedule
import time
from datetime import datetime
import os

def run_weekly_pipeline():
    """Run the complete weekly reporting pipeline."""
    print(f"Starting weekly pipeline at {datetime.now()}")

    try:
        # 1. Generate data
        print("Step 1: Generating data...")
        from generate_data import generate_weekly_sales
        df = generate_weekly_sales()
        print(f"Generated {len(df)} rows of data")

        # 2. Ingest and compute KPIs
        print("Step 2: Ingesting data and computing KPIs...")
        from ingest import compute_kpis
        kpis = compute_kpis(df)
        print(f"Computed KPIs for week {kpis['week_label']}")

        # 3. Generate charts
        print("Step 3: Generating charts...")
        from charts import generate_all_charts
        generate_all_charts(df)

        # 4. Generate Excel report
        print("Step 4: Generating Excel report...")
        from excel_generator import generate_excel_report
        excel_path = f"outputs/reports/weekly_report_{kpis['week_label']}.xlsx"
        os.makedirs(os.path.dirname(excel_path), exist_ok=True)
        generate_excel_report(df, kpis, excel_path)

        # 5. Generate PDF report
        print("Step 5: Generating PDF report...")
        from pdf_generator import create_pdf_report
        import glob
        chart_paths = glob.glob('outputs/charts/*.png')
        pdf_path = f"outputs/reports/weekly_report_{kpis['week_label']}.pdf"
        create_pdf_report(kpis, chart_paths, pdf_path)

        # 6. Send email (optional - requires email config)
        print("Step 6: Sending email report...")
        try:
            from email_sender import send_weekly_report
            send_weekly_report(kpis, excel_path, pdf_path)
        except Exception as e:
            print(f"Email sending failed (configure email_sender.py): {e}")

        print(f"Weekly pipeline completed successfully at {datetime.now()}")

    except Exception as e:
        print(f"Pipeline failed: {e}")
        # Log error to file
        with open('run.log', 'a') as f:
            f.write(f"{datetime.now()}: ERROR - {e}\n")

def run_daily_pipeline():
    """Run a lighter daily pipeline (e.g., just data generation)."""
    print(f"Starting daily pipeline at {datetime.now()}")

    try:
        from generate_data import generate_weekly_sales
        df = generate_weekly_sales(n_rows=50)  # Smaller dataset
        fname = f"data/weekly/daily_sample_{datetime.now().strftime('%Y-%m-%d')}.csv"
        os.makedirs(os.path.dirname(fname), exist_ok=True)
        df.to_csv(fname, index=False)
        print(f"Daily sample generated: {fname}")
    except Exception as e:
        print(f"Daily pipeline failed: {e}")

def main():
    """Main scheduler function."""
    print("Automated Python Reporting System Scheduler")
    print("==========================================")

    # Schedule weekly pipeline (every Monday at 9 AM)
    schedule.every().monday.at("09:00").do(run_weekly_pipeline)

    # Schedule daily pipeline (every day at 6 AM)
    schedule.every().day.at("06:00").do(run_daily_pipeline)

    print("Scheduler started. Waiting for scheduled tasks...")
    print("Weekly reports: Every Monday at 09:00")
    print("Daily samples: Every day at 06:00")
    print("Press Ctrl+C to stop")

    # Run once immediately for testing
    print("\nRunning initial test pipeline...")
    run_weekly_pipeline()

    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == '__main__':
    main()