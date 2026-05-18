"""
Database configuration and initialization
Handles SQLAlchemy setup and database creation
"""

import os
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create SQLAlchemy instance
db = SQLAlchemy()

def init_db(app):
    """Initialize database with Flask app context"""
    db.init_app(app)
    
    with app.app_context():
        # Import all models to register them
        from models.task import Task
        from models.schedule import Schedule, ScheduleSession
        from models.flashcard import Flashcard, FlashcardDeck, FlashcardReview
        from models.thesis import ThesisGoal, ResearchTask, CodeSession, LiteratureEntry
        from models.category import Category
        from models.productivity import ProductivityLog, StudySession
        
        # Create all tables
        db.create_all()
        
        # Initialize default categories if they don't exist
        initialize_default_data()

def initialize_default_data():
    """Initialize default categories and other data"""
    from models.category import Category
    
    default_categories = [
        {'name': 'German', 'color': '#3B82F6', 'icon': '🇩🇪'},
        {'name': 'Thesis', 'color': '#8B5CF6', 'icon': '📚'},
        {'name': 'English', 'color': '#10B981', 'icon': '🇬🇧'},
        {'name': 'Personal', 'color': '#F59E0B', 'icon': '👤'},
        {'name': 'Break', 'color': '#EC4899', 'icon': '☕'},
        {'name': 'Relationship', 'color': '#06B6D4', 'icon': '💝'},
    ]
    
    for cat_data in default_categories:
        existing = Category.query.filter_by(name=cat_data['name']).first()
        if not existing:
            category = Category(**cat_data)
            db.session.add(category)
    
    db.session.commit()

def get_db_session():
    """Get a new database session"""
    return db.session