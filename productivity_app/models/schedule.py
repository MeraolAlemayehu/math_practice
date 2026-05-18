"""
Schedule model for managing weekly timetables and sessions
Supports time slots, day-of-week scheduling, and session tracking
"""

from database import db
from datetime import datetime
from enum import Enum

class DayOfWeek(str, Enum):
    """Day of week enumeration"""
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"

class Schedule(db.Model):
    """Schedule model for weekly time slots"""
    __tablename__ = 'schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    day_of_week = db.Column(db.String(10), nullable=False)
    start_time = db.Column(db.String(5), nullable=False)  # HH:MM format
    end_time = db.Column(db.String(5), nullable=False)    # HH:MM format
    duration_minutes = db.Column(db.Integer, nullable=False)
    
    # Foreign keys
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    
    # Metadata
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sessions = db.relationship('ScheduleSession', backref='schedule', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Schedule {self.title} on {self.day_of_week}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'day_of_week': self.day_of_week,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'duration_minutes': self.duration_minutes,
            'category_id': self.category_id,
            'category': self.category.to_dict() if self.category else None,
            'created_at': self.created_at.isoformat(),
        }
    
    def get_duration_hours(self):
        """Get duration in hours"""
        return self.duration_minutes / 60.0

class ScheduleSession(db.Model):
    """Tracks completed sessions from the schedule"""
    __tablename__ = 'schedule_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedules.id'), nullable=False)
    session_date = db.Column(db.Date, nullable=False)
    completed = db.Column(db.Boolean, default=False)
    duration_minutes_actual = db.Column(db.Integer, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<ScheduleSession {self.session_date}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'schedule_id': self.schedule_id,
            'session_date': self.session_date.isoformat(),
            'completed': self.completed,
            'duration_minutes_actual': self.duration_minutes_actual,
            'notes': self.notes,
            'created_at': self.created_at.isoformat(),
        }
    
    def mark_completed(self):
        """Mark session as completed"""
        self.completed = True
        self.completed_at = datetime.utcnow()