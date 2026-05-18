"""
Thesis models for managing research, coding, literature, and experiments
"""

from database import db
from datetime import datetime

class ThesisGoal(db.Model):
    """Thesis goal and milestone tracking"""
    __tablename__ = 'thesis_goals'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    goal_type = db.Column(db.String(50), nullable=False)  # chapter, experiment, literature_review, milestone
    target_date = db.Column(db.DateTime, nullable=True)
    completion_percentage = db.Column(db.Integer, nullable=False, default=0)
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ThesisGoal {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'goal_type': self.goal_type,
            'target_date': self.target_date.isoformat() if self.target_date else None,
            'completion_percentage': self.completion_percentage,
            'completed': self.completed,
            'created_at': self.created_at.isoformat(),
        }

class ResearchTask(db.Model):
    """Research task tracking for thesis work"""
    __tablename__ = 'research_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('thesis_goals.id'), nullable=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='todo')  # todo, in_progress, completed
    priority = db.Column(db.Integer, nullable=False, default=3)  # 1-5 scale
    estimated_hours = db.Column(db.Float, nullable=False, default=1.0)
    actual_hours = db.Column(db.Float, nullable=False, default=0.0)
    due_date = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<ResearchTask {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'goal_id': self.goal_id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'estimated_hours': self.estimated_hours,
            'actual_hours': self.actual_hours,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat(),
        }

class CodeSession(db.Model):
    """Coding session tracking for thesis development"""
    __tablename__ = 'code_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    duration_minutes = db.Column(db.Integer, nullable=False)
    lines_of_code = db.Column(db.Integer, nullable=True)
    progress_notes = db.Column(db.Text, nullable=True)
    issues_encountered = db.Column(db.Text, nullable=True)
    
    session_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<CodeSession {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'duration_minutes': self.duration_minutes,
            'lines_of_code': self.lines_of_code,
            'progress_notes': self.progress_notes,
            'issues_encountered': self.issues_encountered,
            'session_date': self.session_date.isoformat(),
            'created_at': self.created_at.isoformat(),
        }

class LiteratureEntry(db.Model):
    """Literature review tracking"""
    __tablename__ = 'literature_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    authors = db.Column(db.String(255), nullable=True)
    publication_year = db.Column(db.Integer, nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    summary = db.Column(db.Text, nullable=True)
    key_points = db.Column(db.Text, nullable=True)
    relevance_score = db.Column(db.Integer, nullable=True)  # 1-5 scale
    status = db.Column(db.String(20), nullable=False, default='to_read')  # to_read, reading, completed
    notes = db.Column(db.Text, nullable=True)
    
    date_added = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    date_read = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<LiteratureEntry {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'authors': self.authors,
            'publication_year': self.publication_year,
            'source_url': self.source_url,
            'summary': self.summary,
            'key_points': self.key_points,
            'relevance_score': self.relevance_score,
            'status': self.status,
            'notes': self.notes,
            'date_added': self.date_added.isoformat(),
            'date_read': self.date_read.isoformat() if self.date_read else None,
        }