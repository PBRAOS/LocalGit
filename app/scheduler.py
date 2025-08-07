from apscheduler.schedulers.background import BackgroundScheduler
from app.monitor import scan_and_store_changes

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(scan_and_store_changes, 'cron', hour=0, minute=0)
    scheduler.start()
