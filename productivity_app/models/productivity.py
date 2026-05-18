"""
Productivity and study session tracking models
"""

from database import db
from datetime import datetime

class StudySession(db.Model):
    """Individual study session tracking"""
    __tablename__ = 'study_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)  # German, Thesis, English, Personal
    duration_minutes = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    focus_level = db.Column(db.Integer, nullable=True)  # 1-10 scale
    notes = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<StudySession {self.category} {self.date}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'duration_minutes': self.duration_minutes,
            'date': self.date.isoformat(),
            'focus_level': self.focus_level,
            'notes': self.notes,
            'created_at': self.created_at.isoformat(),
        }

class ProductivityLog(db.Model):
    """Daily productivity metrics and tracking"""
    __tablename__ = 'productivity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True)
    
    # Study hours by category
    german_hours = db.Column(db.Float, nullable=False, default=0.0)
    thesis_hours = db.Column(db.Float, nullable=False, default=0.0)
    english_hours = db.Column(db.Float, nullable=False, default=0.0)
    personal_hours = db.Column(db.Float, nullable=False, default=0.0)
    
    # Task metrics
    tasks_completed = db.Column(db.Integer, nullable=False, default=0)
    tasks_created = db.Column(db.Integer, nullable=False, default=0)
    
    # Flashcard metrics
    flashcards_reviewed = db.Column(db.Integer, nullable=False, default=0)
    flashcards_correct = db.Column(db.Integer, nullable=False, default=0)
    
    # Streak and consistency
    streak_days = db.Column(db.Integer, nullable=False, default=0)
    productivity_score = db.Column(db.Float, nullable=False, default=0.0)  # 0-100 scale
    
    # Metadata
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ProductivityLog {self.date}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'german_hours': self.german_hours,
            'thesis_hours': self.thesis_hours,
            'english_hours': self.english_hours,
            'personal_hours': self.personal_hours,
            'tasks_completed': self.tasks_completed,
            'flashcards_reviewed': self.flashcards_reviewed,
            'streak_days': self.streak_days,
            'productivity_score': self.productivity_score,
            'created_at': self.created_at.isoformat(),
        }
    
    def get_total_hours(self):
        """Get total study hours for the day"""
        return self.german_hours + self.thesis_hours + self.english_hours + self.personal_hours
    
    def calculate_productivity_score(self):
        """Calculate productivity score based on goals"""
        # Target weekly hours: German 14, Thesis 24, English 16
        # Daily targets: German 2, Thesis 3.4, English 2.3
        total = self.get_total_hours()
        score = min(100, (total / 8) * 100)  # 8 hours per day is target
        self.productivity_score = score
        return score