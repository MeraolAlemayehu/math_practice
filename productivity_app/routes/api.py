"""
API routes for AJAX requests and integration
"""

from flask import Blueprint, jsonify, request
from models.category import Category
from models.task import Task
from models.productivity import ProductivityLog, StudySession
from database import db
from datetime import date, datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/categories')
def get_categories():
    """Get all categories"""
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories])

@api_bp.route('/today-stats')
def today_stats():
    """Get today's statistics"""
    today = date.today()
    
    # Get or create today's log
    today_log = ProductivityLog.query.filter_by(date=today).first()
    if not today_log:
        today_log = ProductivityLog(date=today)
        db.session.add(today_log)
        db.session.commit()
    
    return jsonify(today_log.to_dict())

@api_bp.route('/today-hours', methods=['POST'])
def update_today_hours():
    """Update today's study hours"""
    today = date.today()
    data = request.get_json()
    
    log = ProductivityLog.query.filter_by(date=today).first()
    if not log:
        log = ProductivityLog(date=today)
        db.session.add(log)
    
    # Update hours for specific category
    category = data.get('category')
    hours = float(data.get('hours', 0))
    
    if category == 'german':
        log.german_hours += hours
    elif category == 'thesis':
        log.thesis_hours += hours
    elif category == 'english':
        log.english_hours += hours
    elif category == 'personal':
        log.personal_hours += hours
    
    log.calculate_productivity_score()
    db.session.commit()
    
    return jsonify({'status': 'success', 'log': log.to_dict()})

@api_bp.route('/log-study-session', methods=['POST'])
def log_study_session_api():
    """Log a study session"""
    data = request.get_json()
    
    session = StudySession(
        category=data.get('category'),
        duration_minutes=int(data.get('duration_minutes', 0)),
        date=datetime.fromisoformat(data.get('date')).date() if data.get('date') else date.today(),
        focus_level=int(data.get('focus_level', 5)) if data.get('focus_level') else None,
        notes=data.get('notes'),
    )
    
    db.session.add(session)
    
    # Update today's productivity log
    today = date.today()
    log = ProductivityLog.query.filter_by(date=today).first()
    if not log:
        log = ProductivityLog(date=today)
        db.session.add(log)
    
    hours = session.duration_minutes / 60
    
    if session.category == 'german':
        log.german_hours += hours
    elif session.category == 'thesis':
        log.thesis_hours += hours
    elif session.category == 'english':
        log.english_hours += hours
    elif session.category == 'personal':
        log.personal_hours += hours
    
    log.calculate_productivity_score()
    db.session.commit()
    
    return jsonify({'status': 'success', 'session': session.to_dict()})

@api_bp.route('/today-tasks')
def today_tasks_api():
    """Get today's tasks"""
    today = date.today()
    
    tasks = Task.query.filter(
        Task.due_date >= datetime.combine(today, datetime.min.time()),
        Task.due_date <= datetime.combine(today, datetime.max.time()),
    ).order_by(Task.priority.desc()).all()
    
    return jsonify([t.to_dict() for t in tasks])

@api_bp.route('/upcoming-tasks')
def upcoming_tasks_api():
    """Get upcoming tasks"""
    days = request.args.get('days', 7, type=int)
    today = date.today()
    future_date = today + timedelta(days=days)
    
    tasks = Task.query.filter(
        Task.due_date >= datetime.combine(today, datetime.min.time()),
        Task.due_date <= datetime.combine(future_date, datetime.max.time()),
        Task.status != 'completed'
    ).order_by(Task.due_date).all()
    
    return jsonify([t.to_dict() for t in tasks])

@api_bp.route('/quick-task', methods=['POST'])
def quick_task():
    """Quickly create a task from quick input"""
    data = request.get_json()
    
    # Parse task from input - format: "title @category #priority"
    text = data.get('text', '').strip()
    
    # Default values
    title = text
    category_id = 1
    priority = 'medium'
    
    # Parse category
    if '@' in text:
        text_parts = text.split('@')
        title = text_parts[0].strip()
        category_part = text_parts[1].split('#')[0].strip().lower()
        
        category = Category.query.filter(
            db.func.lower(Category.name) == category_part
        ).first()
        if category:
            category_id = category.id
    
    # Parse priority
    if '#' in text:
        priority_part = text.split('#')[1].strip().lower()
        if priority_part in ['high', 'medium', 'low']:
            priority = priority_part
    
    task = Task(
        title=title,
        category_id=category_id,
        priority=priority,
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({'status': 'success', 'task': task.to_dict()})

@api_bp.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({'error': 'Not found'}), 404

@api_bp.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({'error': 'Server error'}), 500

from datetime import timedelta