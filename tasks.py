import os
import requests
from time import monotonic
from app import Measurement
from celery import Celery
from celery.schedules import crontab
from app import app, db, TargetURL
from datetime import datetime, timedelta

# Initialize Celery
# If you are running locally without Docker yet, ensure Redis is running on localhost
redis_url = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
celery = Celery('tasks', broker=redis_url)

# The Scheduler (Celery Beat)
# This wakes up every 1 minute to check if any URLs need to be queued
celery.conf.beat_schedule = {
    'check-urls-every-minute': {
        'task': 'tasks.queue_due_pings',
        'schedule': crontab(minute='*'), # Runs every minute
    },
}

@celery.task
def queue_due_pings():
    """Reads the database and spawns individual ping tasks only if they are due."""
    with app.app_context():
        active_targets = TargetURL.query.filter_by(is_active=True).all()
        now = datetime.utcnow()
        queued_count = 0
        
        for target in active_targets:
            # If it has never been pinged, OR if enough time has passed since the last ping
            if target.last_pinged_at is None or now >= (target.last_pinged_at + timedelta(minutes=target.interval_minutes)):
                
                # Send it to the worker queue
                ping_url.delay(target.id)
                
                # Update the timestamp immediately so it doesn't get queued again next minute
                target.last_pinged_at = now
                queued_count += 1
                
        # Commit the timestamp updates to the database
        db.session.commit()
        return f"Queued {queued_count} URLs for pinging."

@celery.task
def ping_url(target_id):
    with app.app_context():
        target = db.session.get(TargetURL, target_id)
        if not target or not target.is_active:
            return
        url = target.url
        db.session.remove()
        started = monotonic()
        status = None
        try:
            with requests.get(url, timeout=10, stream=True, allow_redirects=False) as response:
                status = response.status_code
        except requests.RequestException:
            pass
        elapsed = round((monotonic() - started) * 1000)
        if db.session.get(TargetURL, target_id, with_for_update=True):
            db.session.add(Measurement(target_id=target_id, checked_at=datetime.utcnow(),
                                       status=status, elapsed_ms=elapsed))
            db.session.commit()
        return status
