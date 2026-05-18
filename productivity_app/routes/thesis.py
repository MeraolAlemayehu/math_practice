"""
Thesis management route handler
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.thesis import ThesisGoal, ResearchTask, CodeSession, LiteratureEntry
from database import db
from datetime import datetime

thesis_bp = Blueprint('thesis', __name__, url_prefix='/thesis')

@thesis_bp.route('/')
def thesis_dashboard():
    """Thesis workspace dashboard"""
    goals = ThesisGoal.query.all()
    incomplete_goals = [g for g in goals if not g.completed]
    
    # Calculate overall progress
    if incomplete_goals:
        overall_progress = sum(g.completion_percentage for g in incomplete_goals) / len(incomplete_goals)
    else:
        overall_progress = 100 if goals else 0
    
    # Get recent activities
    recent_tasks = ResearchTask.query.order_by(ResearchTask.created_at.desc()).limit(5).all()
    recent_sessions = CodeSession.query.order_by(CodeSession.session_date.desc()).limit(5).all()
    
    return render_template(
        'thesis/dashboard.html',
        goals=incomplete_goals,
        overall_progress=overall_progress,
        recent_tasks=recent_tasks,
        recent_sessions=recent_sessions,
    )

@thesis_bp.route('/goal/create', methods=['POST'])
def create_goal():
    """Create a thesis goal"""
    data = request.get_json()
    
    target_date = None
    if data.get('target_date'):
        target_date = datetime.fromisoformat(data['target_date'])
    
    goal = ThesisGoal(
        title=data.get('title'),
        description=data.get('description'),
        goal_type=data.get('goal_type'),
        target_date=target_date,
    )
    
    db.session.add(goal)
    db.session.commit()
    
    return jsonify({'status': 'success', 'goal': goal.to_dict()})

@thesis_bp.route('/goal/<int:goal_id>/update', methods=['POST'])
def update_goal(goal_id):
    """Update thesis goal progress"""
    goal = ThesisGoal.query.get_or_404(goal_id)
    data = request.get_json()
    
    goal.completion_percentage = int(data.get('completion_percentage', goal.completion_percentage))
    goal.description = data.get('description', goal.description)
    
    if data.get('completed'):
        goal.completed = True
        goal.completed_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'goal': goal.to_dict()})

@thesis_bp.route('/research-task/create', methods=['POST'])
def create_research_task():
    """Create a research task"""
    data = request.get_json()
    
    due_date = None
    if data.get('due_date'):
        due_date = datetime.fromisoformat(data['due_date'])
    
    task = ResearchTask(
        goal_id=int(data.get('goal_id')) if data.get('goal_id') else None,
        title=data.get('title'),
        description=data.get('description'),
        priority=int(data.get('priority', 3)),
        estimated_hours=float(data.get('estimated_hours', 1.0)),
        due_date=due_date,
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({'status': 'success', 'task': task.to_dict()})

@thesis_bp.route('/research-task/<int:task_id>/update', methods=['POST'])
def update_research_task(task_id):
    """Update research task"""
    task = ResearchTask.query.get_or_404(task_id)
    data = request.get_json()
    
    task.status = data.get('status', task.status)
    task.actual_hours = float(data.get('actual_hours', task.actual_hours))
    task.description = data.get('description', task.description)
    
    if data.get('status') == 'completed':
        task.completed_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'task': task.to_dict()})

@thesis_bp.route('/code-session/log', methods=['POST'])
def log_code_session():
    """Log a coding session"""
    data = request.get_json()
    
    session = CodeSession(
        title=data.get('title'),
        description=data.get('description'),
        duration_minutes=int(data.get('duration_minutes', 0)),
        lines_of_code=int(data.get('lines_of_code', 0)) if data.get('lines_of_code') else None,
        progress_notes=data.get('progress_notes'),
        issues_encountered=data.get('issues_encountered'),
        session_date=datetime.fromisoformat(data.get('session_date')) if data.get('session_date') else datetime.utcnow(),
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({'status': 'success', 'session': session.to_dict()})

@thesis_bp.route('/literature/create', methods=['POST'])
def create_literature_entry():
    """Create a literature entry"""
    data = request.get_json()
    
    entry = LiteratureEntry(
        title=data.get('title'),
        authors=data.get('authors'),
        publication_year=int(data.get('publication_year')) if data.get('publication_year') else None,
        source_url=data.get('source_url'),
        summary=data.get('summary'),
        key_points=data.get('key_points'),
        relevance_score=int(data.get('relevance_score', 3)) if data.get('relevance_score') else None,
        status=data.get('status', 'to_read'),
    )
    
    db.session.add(entry)
    db.session.commit()
    
    return jsonify({'status': 'success', 'entry': entry.to_dict()})

@thesis_bp.route('/literature/<int:entry_id>/update', methods=['POST'])
def update_literature(entry_id):
    """Update literature entry"""
    entry = LiteratureEntry.query.get_or_404(entry_id)
    data = request.get_json()
    
    entry.status = data.get('status', entry.status)
    entry.summary = data.get('summary', entry.summary)
    entry.key_points = data.get('key_points', entry.key_points)
    entry.relevance_score = int(data.get('relevance_score', entry.relevance_score)) if data.get('relevance_score') else entry.relevance_score
    entry.notes = data.get('notes', entry.notes)
    
    if data.get('status') == 'completed':
        entry.date_read = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'entry': entry.to_dict()})

@thesis_bp.route('/api/goals')
def get_goals():
    """Get all thesis goals"""
    goals = ThesisGoal.query.all()
    return jsonify([g.to_dict() for g in goals])

@thesis_bp.route('/api/research-tasks')
def get_research_tasks():
    """Get all research tasks"""
    tasks = ResearchTask.query.filter_by(status='todo').all()
    return jsonify([t.to_dict() for t in tasks])

@thesis_bp.route('/api/literature')
def get_literature():
    """Get all literature entries"""
    status = request.args.get('status', 'all')
    
    if status != 'all':
        entries = LiteratureEntry.query.filter_by(status=status).all()
    else:
        entries = LiteratureEntry.query.all()
    
    return jsonify([e.to_dict() for e in entries])