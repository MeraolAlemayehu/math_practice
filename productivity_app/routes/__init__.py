"""
Routes package initialization
Imports all blueprints for Flask app
"""

from routes.dashboard import dashboard_bp
from routes.tasks import tasks_bp
from routes.schedule import schedule_bp
from routes.flashcards import flashcards_bp
from routes.thesis import thesis_bp
from routes.analytics import analytics_bp
from routes.api import api_bp

__all__ = [
    'dashboard_bp',
    'tasks_bp',
    'schedule_bp',
    'flashcards_bp',
    'thesis_bp',
    'analytics_bp',
    'api_bp',
]