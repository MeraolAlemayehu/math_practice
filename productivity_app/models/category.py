"""
Category model for organizing tasks and schedules
"""

from database import db
from datetime import datetime

class Category(db.Model):
    """Category model for tasks and schedules"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    color = db.Column(db.String(7), nullable=False, default='#3B82F6')
    icon = db.Column(db.String(10), nullable=False, default='📌')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    tasks = db.relationship('Task', backref='category', lazy='dynamic', cascade='all, delete-orphan')
    schedules = db.relationship('Schedule', backref='category', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Category {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'icon': self.icon,
        }