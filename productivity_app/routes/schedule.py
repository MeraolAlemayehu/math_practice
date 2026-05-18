"""
Schedule route handler for weekly timetable management
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.schedule import Schedule, ScheduleSession, DayOfWeek
from models.category import Category
from database import db
from datetime import datetime, date, timedelta

schedule_bp = Blueprint('schedule', __name__, url_prefix='/schedule')

@schedule_bp.route('/')
def view_schedule():
    """View weekly schedule"""
    # Get all schedules organized by day
    schedule_by_day = {}
    days_order = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
    
    for day in days_order:
        schedule_by_day[day] = Schedule.query.filter_by(day_of_week=day).order_by(Schedule.start_time).all()
    
    return render_template('schedule/weekly.html', schedule_by_day=schedule_by_day, days=days_order)

@schedule_bp.route('/create', methods=['GET', 'POST'])
def create_schedule():
    """Create a new schedule entry"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Calculate duration in minutes
        start = datetime.strptime(data.get('start_time'), '%H:%M')
        end = datetime.strptime(data.get('end_time'), '%H:%M')
        duration = int((end - start).total_seconds() / 60)
        
        schedule = Schedule(
            title=data.get('title'),
            day_of_week=data.get('day_of_week'),
            start_time=data.get('start_time'),
            end_time=data.get('end_time'),
            duration_minutes=duration,
            category_id=int(data.get('category_id', 1)),
        )
        
        db.session.add(schedule)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'status': 'success', 'schedule': schedule.to_dict()})
        return redirect(url_for('schedule.view_schedule'))
    
    categories = Category.query.all()
    days = [day.value for day in DayOfWeek]
    return render_template('schedule/create.html', categories=categories, days=days)

@schedule_bp.route('/<int:schedule_id>/edit', methods=['GET', 'POST'])
def edit_schedule(schedule_id):
    """Edit schedule entry"""
    schedule = Schedule.query.get_or_404(schedule_id)
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        schedule.title = data.get('title', schedule.title)
        schedule.day_of_week = data.get('day_of_week', schedule.day_of_week)
        schedule.start_time = data.get('start_time', schedule.start_time)
        schedule.end_time = data.get('end_time', schedule.end_time)
        schedule.category_id = int(data.get('category_id', schedule.category_id))
        
        # Recalculate duration
        start = datetime.strptime(schedule.start_time, '%H:%M')
        end = datetime.strptime(schedule.end_time, '%H:%M')
        schedule.duration_minutes = int((end - start).total_seconds() / 60)
        
        db.session.commit()
        
        if request.is_json:
            return jsonify({'status': 'success', 'schedule': schedule.to_dict()})
        return redirect(url_for('schedule.view_schedule'))
    
    categories = Category.query.all()
    days = [day.value for day in DayOfWeek]
    return render_template('schedule/edit.html', schedule=schedule, categories=categories, days=days)

@schedule_bp.route('/<int:schedule_id>/delete', methods=['POST'])
def delete_schedule(schedule_id):
    """Delete schedule entry"""
    schedule = Schedule.query.get_or_404(schedule_id)
    db.session.delete(schedule)
    db.session.commit()
    
    if request.is_json:
        return jsonify({'status': 'success'})
    return redirect(url_for('schedule.view_schedule'))

@schedule_bp.route('/session/log', methods=['POST'])
def log_session():
    """Log a completed schedule session"""
    data = request.get_json()
    
    session = ScheduleSession(
        schedule_id=int(data.get('schedule_id')),
        session_date=datetime.fromisoformat(data.get('session_date')).date(),
        completed=data.get('completed', True),
        duration_minutes_actual=int(data.get('duration_minutes_actual', 0)) if data.get('duration_minutes_actual') else None,
        notes=data.get('notes'),
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({'status': 'success', 'session': session.to_dict()})

@schedule_bp.route('/session/<int:session_id>/complete', methods=['POST'])
def complete_session(session_id):
    """Mark schedule session as completed"""
    session = ScheduleSession.query.get_or_404(session_id)
    session.mark_completed()
    db.session.commit()
    
    return jsonify({'status': 'success', 'session': session.to_dict()})

@schedule_bp.route('/api/by-day/<day>')
def schedules_by_day(day):
    """Get schedules for a specific day"""
    schedules = Schedule.query.filter_by(day_of_week=day).order_by(Schedule.start_time).all()
    return jsonify([s.to_dict() for s in schedules])

@schedule_bp.route('/api/sessions/<int:schedule_id>')
def get_schedule_sessions(schedule_id):
    """Get all sessions for a schedule"""
    schedule = Schedule.query.get_or_404(schedule_id)
    sessions = ScheduleSession.query.filter_by(schedule_id=schedule_id).all()
    return jsonify([s.to_dict() for s in sessions])