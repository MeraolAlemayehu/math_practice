"""
Dashboard route handler
Shows overview of all productivity metrics and today's tasks
"""

from flask import Blueprint, render_template
from models.task import Task, TaskStatus
from models.flashcard import Flashcard
from models.productivity import ProductivityLog, StudySession
from models.schedule import Schedule, ScheduleSession
from models.thesis import ThesisGoal
from datetime import datetime, date, timedelta
from database import db

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
def dashboard():
    """Main dashboard view"""
    today = date.today()
    
    # Today's tasks
    today_tasks = Task.query.filter(
        Task.due_date >= datetime.combine(today, datetime.min.time()),
        Task.due_date <= datetime.combine(today, datetime.max.time()),
    ).order_by(Task.priority.desc()).all()
    
    # Upcoming tasks (next 7 days)
    next_week = today + timedelta(days=7)
    upcoming_tasks = Task.query.filter(
        Task.due_date > datetime.combine(today, datetime.max.time()),
        Task.due_date <= datetime.combine(next_week, datetime.max.time()),
        Task.status != TaskStatus.COMPLETED.value
    ).order_by(Task.due_date).limit(10).all()
    
    # Get or create today's productivity log
    today_log = ProductivityLog.query.filter_by(date=today).first()
    if not today_log:
        today_log = ProductivityLog(date=today)
        db.session.add(today_log)
        db.session.commit()
    
    # Flashcards due for review
    due_flashcards = Flashcard.query.filter(
        Flashcard.next_review <= datetime.utcnow()
    ).count()
    
    # Thesis goals
    thesis_goals = ThesisGoal.query.filter_by(completed=False).all()
    overall_thesis_progress = 0
    if thesis_goals:
        overall_thesis_progress = sum(g.completion_percentage for g in thesis_goals) / len(thesis_goals)
    
    # Completed today
    today_completed = Task.query.filter(
        Task.completed_at >= datetime.combine(today, datetime.min.time()),
        Task.completed_at <= datetime.combine(today, datetime.max.time()),
    ).count()
    
    # Study sessions this week
    week_start = today - timedelta(days=today.weekday())
    week_sessions = StudySession.query.filter(
        StudySession.date >= week_start,
        StudySession.date <= today
    ).all()
    
    weekly_hours = {
        'German': 0,
        'Thesis': 0,
        'English': 0,
        'Personal': 0,
    }
    
    for session in week_sessions:
        category = session.category
        if category in weekly_hours:
            weekly_hours[category] += session.duration_minutes / 60
    
    # Productivity streak
    streak_days = calculate_streak()
    
    # Get today's scheduled sessions
    today_day = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'][today.weekday()]
    today_schedules = Schedule.query.filter_by(day_of_week=today_day).all()
    
    return render_template(
        'dashboard.html',
        today_tasks=today_tasks,
        upcoming_tasks=upcoming_tasks,
        today_log=today_log,
        due_flashcards=due_flashcards,
        thesis_progress=overall_thesis_progress,
        tasks_completed_today=today_completed,
        weekly_hours=weekly_hours,
        streak_days=streak_days,
        today_schedules=today_schedules,
    )

def calculate_streak():
    """Calculate current productivity streak"""
    today = date.today()
    current_date = today
    streak = 0
    
    while True:
        log = ProductivityLog.query.filter_by(date=current_date).first()
        if log and log.get_total_hours() > 0:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
        
        if streak > 365:  # Prevent infinite loop
            break
    
    return streak