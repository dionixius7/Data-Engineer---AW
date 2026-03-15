import sys
import time

import click
import schedule

from app.controllers.datalanding_controller import DatalandingController
from app.controllers.cleaning_controller    import CleaningController
from app.controllers.report_controller      import ReportController
from app.views.report_view import (
    render_pipeline_summary,
    render_sales_performance,
    render_after_sales_priority,
)
from app.utils.logger import get_logger

logger = get_logger("main")


# ─────────────────────────────────────────────────────────────────────────────
# Pipeline steps
# ─────────────────────────────────────────────────────────────────────────────

def run_datalanding(folder: str | None, backfill: bool = False) -> None:
    ctrl = DatalandingController()
    if backfill:
        results = ctrl.run_backfill(folder)
        render_pipeline_summary(
            {r["file"]: r["status"] for r in results},
            title="Datalanding Backfill Summary",
        )
    else:
        result = ctrl.run_today(folder)
        render_pipeline_summary(result, title="Datalanding Summary")


def run_cleaning() -> None:
    ctrl = CleaningController()
    summary = ctrl.run()
    render_pipeline_summary(summary, title="Cleaning Summary (rows loaded)")


def run_report(export_csv: bool = True) -> None:
    ctrl = ReportController()
    data = ctrl.build_and_fetch_all()
    render_sales_performance(data["sales_performance"], export_csv=export_csv)
    render_after_sales_priority(data["after_sales_priority"], export_csv=export_csv)


def run_all(folder: str | None, export_csv: bool = True) -> None:
    logger.info("════ Starting full daily ETL pipeline ════")
    run_datalanding(folder)
    run_cleaning()
    run_report(export_csv)
    logger.info("════ Daily ETL pipeline complete ════")


# ─────────────────────────────────────────────────────────────────────────────
# CLI interface
# ─────────────────────────────────────────────────────────────────────────────

@click.command()
@click.option(
    "--task",
    type=click.Choice(
        ["all", "datalanding", "backfill", "cleaning", "report"],
        case_sensitive=False,
    ),
    default="all",
    show_default=True,
    help="Pipeline task to execute.",
)
@click.option(
    "--folder",
    default=None,
    help="Override the CSV source folder path.",
)
@click.option(
    "--no-csv",
    "no_csv",
    is_flag=True,
    default=False,
    help="Suppress CSV export of reports.",
)
@click.option(
    "--schedule",
    "use_schedule",
    is_flag=True,
    default=False,
    help="Keep process alive and run daily at 08:00.",
)
def main(task: str, folder: str | None, no_csv: bool, use_schedule: bool) -> None:
    export_csv = not no_csv

    def execute() -> None:
        try:
            if task == "all":
                run_all(folder, export_csv)
            elif task == "datalanding":
                run_datalanding(folder, backfill=False)
            elif task == "backfill":
                run_datalanding(folder, backfill=True)
            elif task == "cleaning":
                run_cleaning()
            elif task == "report":
                run_report(export_csv)
        except Exception as exc:
            logger.error("Pipeline failed: %s", exc, exc_info=True)
            if not use_schedule:
                sys.exit(1)

    execute()  # run immediately

    if use_schedule:
        from app.config.settings import app_config
        stype = app_config.schedule_type.strip().lower()
        sval  = app_config.schedule_value.strip()

        if stype == "daily_at":
            schedule.every().day.at(sval).do(execute)
            logger.info("Scheduler started – pipeline runs daily at %s.", sval)
        elif stype == "every_minutes":
            schedule.every(int(sval)).minutes.do(execute)
            logger.info("Scheduler started – pipeline runs every %s minute(s).", sval)
        elif stype == "every_hours":
            schedule.every(int(sval)).hours.do(execute)
            logger.info("Scheduler started – pipeline runs every %s hour(s).", sval)
        else:
            logger.warning(
                "Unknown SCHEDULE_TYPE '%s'. Falling back to daily at 08:00.", stype
            )
            schedule.every().day.at("08:00").do(execute)

        while True:
            schedule.run_pending()
            time.sleep(30)


if __name__ == "__main__":
    main()
