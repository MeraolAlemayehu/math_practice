"""
Analytics and productivity reporting route handler
"""

from flask import Blueprint, render_template, request, jsonify
from models.productivity import ProductivityLog, StudySession
from models.task import Task, TaskStatus
from models.flashcard import Flashcard, FlashcardReview
from database import db
from datetime import datetime, date, timedelta
from sqlalchemy import func

analytics_bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@analytics_bp.route('/')
def analytics_dashboard():
    """Main analytics dashboard"""
    # Get data for the last 30 days
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    # Calculate metrics
    total_hours = sum(log.get_total_hours() for log in logs)
    total_tasks = sum(log.tasks_completed for log in logs)
    total_flashcards = sum(log.flashcards_reviewed for log in logs)
    avg_daily_hours = total_hours / 30 if logs else 0
    
    # Get category breakdown
    category_hours = {
        'German': sum(log.german_hours for log in logs),
        'Thesis': sum(log.thesis_hours for log in logs),
        'English': sum(log.english_hours for log in logs),
        'Personal': sum(log.personal_hours for log in logs),
    }
    
    return render_template(
        'analytics/dashboard.html',
        total_hours=total_hours,
        total_tasks=total_tasks,
        total_flashcards=total_flashcards,
        avg_daily_hours=avg_daily_hours,
        category_hours=category_hours,
        logs=logs,
    )

@analytics_bp.route('/weekly-report')
def weekly_report():
    """Weekly productivity report"""
    end_date = date.today()
    start_date = end_date - timedelta(days=7)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    daily_data = []
    for log in logs:
        daily_data.append({
            'date': log.date.isoformat(),
            'german': log.german_hours,
            'thesis': log.thesis_hours,
            'english': log.english_hours,
            'personal': log.personal_hours,
            'tasks': log.tasks_completed,
            'flashcards': log.flashcards_reviewed,
        })
    
    return render_template('analytics/weekly.html', daily_data=daily_data)

@analytics_bp.route('/api/daily-hours')
def get_daily_hours():
    """Get daily study hours for last 30 days"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    data = {
        'dates': [log.date.isoformat() for log in logs],
        'german': [log.german_hours for log in logs],
        'thesis': [log.thesis_hours for log in logs],
        'english': [log.english_hours for log in logs],
        'personal': [log.personal_hours for log in logs],
    }
    
    return jsonify(data)

@analytics_bp.route('/api/task-completion')
def get_task_completion():
    """Get task completion trends"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    data = {
        'dates': [log.date.isoformat() for log in logs],
        'completed': [log.tasks_completed for log in logs],
        'created': [log.tasks_created for log in logs],
    }
    
    return jsonify(data)

@analytics_bp.route('/api/flashcard-stats')
def get_flashcard_stats():
    """Get flashcard review statistics"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    data = {
        'dates': [log.date.isoformat() for log in logs],
        'reviewed': [log.flashcards_reviewed for log in logs],
        'correct': [log.flashcards_correct for log in logs],
    }
    
    return jsonify(data)

@analytics_bp.route('/api/productivity-score')
def get_productivity_score():
    """Get daily productivity scores"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    data = {
        'dates': [log.date.isoformat() for log in logs],
        'scores': [log.productivity_score for log in logs],
    }
    
    return jsonify(data)

@analytics_bp.route('/api/category-breakdown')
def get_category_breakdown():
    """Get category hours breakdown"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    logs = ProductivityLog.query.filter(
        ProductivityLog.date >= start_date,
        ProductivityLog.date <= end_date
    ).all()
    
    total_german = sum(log.german_hours for log in logs)
    total_thesis = sum(log.thesis_hours for log in logs)
    total_english = sum(log.english_hours for log in logs)
    total_personal = sum(log.personal_hours for log in logs)
    
    data = {
        'categories': ['German', 'Thesis', 'English', 'Personal'],
        'hours': [total_german, total_thesis, total_english, total_personal],
        'colors': ['#3B82F6', '#8B5CF6', '#10B981', '#F59E0B'],
    }
    
    return jsonify(data)

@analytics_bp.route('/api/study-sessions')
def get_study_sessions():
    """Get all study sessions"""
    days = request.args.get('days', 30, type=int)
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    sessions = StudySession.query.filter(
        StudySession.date >= start_date,
        StudySession.date <= end_date
    ).all()
    
    return jsonify([s.to_dict() for s in sessions])

@analytics_bp.route('/productivity-heatmap')
def productivity_heatmap():
    """Productivity heatmap view"""
    year = request.args.get('year', datetime.now().year, type=int)
    
    logs = ProductivityLog.query.filter(
        db.func.year(ProductivityLog.date) == year
    ).all()
    
    heatmap_data = {}
    for log in logs:
        week = log.date.isocalendar()[1]
        day = log.date.weekday()
        key = f"{week}-{day}"
        heatmap_data[key] = log.productivity_score
    
    return render_template('analytics/heatmap.html', heatmap_data=heatmap_data, year=year)