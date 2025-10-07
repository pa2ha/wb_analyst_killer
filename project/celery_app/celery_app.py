
from celery import Celery
from config import settings
from celery.schedules import crontab
import logging
from Users.logging import LOGGING_CONFIG
import logging.config


logging.config.dictConfig(LOGGING_CONFIG)

celery_app = Celery('Fastapi_proj',
                    broker=settings.CELERY_BROKER_URL,
                    backend=settings.CELERY_RESULT_BACKEND,
                    include=['Users.tasks'])



@celery_app.task(name="pagman")
def create_task(task_type):
    return True


celery_app.conf.beat_schedule = {
    # Каждую субботу в 2:00
    'weekly-saturday-2am': {
        'task': 'pereodic_import_reports_task',
        'schedule': crontab(hour=2, minute=0, day_of_week=6),
    },
    'weekly-saturday-3am': {
        'task': 'pereodic_import_orders_task',
        'schedule': crontab(hour=3, minute=0, day_of_week=6),
    },
    'weekly-saturday-4am': {
        'task': 'pereodic_import_sales_task',
        'schedule': crontab(hour=4, minute=0, day_of_week=6),
}
}

# celery_app.conf.beat_schedule = {

#     'every-15-min': {
#         'task': 'pereodic_import_reports_task',
#         'schedule': crontab(minute='*/2'),
#     },

# }