import logging

LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(levelname)s - %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
    },
    'handlers': {
        'reports': {
            'class': 'logging.handlers.TimedRotatingFileHandler',
            'filename': 'logs/celery/reports.log',
            'formatter': 'standard',
            'level': 'DEBUG',
            'when': 'D',
            'backupCount': 30,
            'interval': 1,
        },
        'orders': {
            'class': 'logging.handlers.TimedRotatingFileHandler',
            'filename': 'logs/celery/orders.log',
            'formatter': 'standard',
            'level': 'DEBUG',
            'when': 'D',
            'backupCount': 30,
            'interval': 1,
        },
        'sales': {
            'class': 'logging.handlers.TimedRotatingFileHandler',
            'filename': 'logs/celery/sales.log',
            'formatter': 'standard',
            'level': 'DEBUG',
            'when': 'D',
            'backupCount': 30,
            'interval': 1,
        },
    },
    'loggers': {
        'reports': {
            'handlers': ['reports'],
            'level': 'DEBUG',
            'propagate': False
        },
        'orders': {
            'handlers': ['orders'],
            'level': 'DEBUG',
            'propagate': False
        },
        'sales': {
            'handlers': ['sales'],
            'level': 'DEBUG',
            'propagate': False
        },
    }
}
