from app.main import app
from app.scheduler import start_scheduler
from app.monitor import scan_and_store_changes
import uvicorn

scan_and_store_changes()

if __name__ == "__main__":
    start_scheduler()
    uvicorn.run(app, host="0.0.0.0", port=8000)
