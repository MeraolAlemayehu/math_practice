"""
Main Flask application for Productivity Dashboard
Full-stack web app combining Trello, Notion, and flashcard system
"""

from flask import Flask, render_template, jsonify, request, redirect, url_for
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, db, get_db_session
from models.task import Task, TaskStatus
from models.schedule import Schedule, ScheduleSession
from models.flashcard import Flashcard, FlashcardDeck, FlashcardReview
from models.category import Category
from models.thesis import ThesisGoal, ResearchTask, CodeSession, LiteratureEntry
from models.productivity import ProductivityLog, StudySession
from datetime import datetime, timedelta, date
from functools import wraps
import json

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///productivity.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    from routes.dashboard import dashboard_bp
    from routes.tasks import tasks_bp
    from routes.schedule import schedule_bp
    from routes.flashcards import flashcards_bp
    from routes.thesis import thesis_bp
    from routes.analytics import analytics_bp
    from routes.api import api_bp
    
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(schedule_bp)
    app.register_blueprint(flashcards_bp)
    app.register_blueprint(thesis_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(api_bp)
    
    @app.template_filter('format_time')
    def format_time(time_str):
        """Format time string"""
        if time_str:
            return time_str
        return ""
    
    @app.template_filter('format_date')
    def format_date_filter(dt):
        """Format date for display"""
        if dt:
            return dt.strftime('%Y-%m-%d') if isinstance(dt, datetime) else dt.isoformat()
        return ""
    
    @app.template_filter('humanize_duration')
    def humanize_duration(minutes):
        """Convert minutes to human readable format"""
        if minutes < 60:
            return f"{int(minutes)}m"
        hours = minutes / 60
        return f"{hours:.1f}h"
    
    @app.context_processor
    def inject_categories():
        """Inject categories into all templates"""
        categories = Category.query.all()
        return {'all_categories': categories}
    
    return app

# Create Flask app instance
app = create_app()

if __name__ == '__main__':
    # Run development server
    app.run(debug=True, host='0.0.0.0', port=5000)