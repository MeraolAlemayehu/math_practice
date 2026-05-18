"""
Tasks route handler with Kanban board functionality
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.task import Task, TaskStatus, TaskPriority
from models.category import Category
from database import db
from datetime import datetime, timedelta

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')

@tasks_bp.route('/')
def tasks_list():
    """Display tasks in Kanban board layout"""
    # Get all categories for filtering
    categories = Category.query.all()
    
    # Get all tasks organized by status
    tasks_by_status = {
        TaskStatus.TODO.value: [],
        TaskStatus.IN_PROGRESS.value: [],
        TaskStatus.COMPLETED.value: [],
        TaskStatus.DELAYED.value: [],
    }
    
    tasks = Task.query.order_by(Task.priority.desc(), Task.due_date).all()
    
    for task in tasks:
        status = task.status
        if status in tasks_by_status:
            tasks_by_status[status].append(task)
    
    return render_template(
        'tasks/board.html',
        tasks_by_status=tasks_by_status,
        categories=categories,
        statuses=[s.value for s in TaskStatus]
    )

@tasks_bp.route('/create', methods=['GET', 'POST'])
def create_task():
    """Create a new task"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        due_date = None
        if data.get('due_date'):
            due_date = datetime.fromisoformat(data['due_date'])
        
        task = Task(
            title=data.get('title'),
            description=data.get('description', ''),
            category_id=int(data.get('category_id', 1)),
            priority=data.get('priority', TaskPriority.MEDIUM.value),
            due_date=due_date,
            estimated_hours=float(data.get('estimated_hours', 1.0)),
            tags=data.get('tags', ''),
            is_recurring=data.get('is_recurring', False) in [True, 'true', 'on'],
            recurrence_pattern=data.get('recurrence_pattern'),
        )
        
        db.session.add(task)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'id': task.id, 'status': 'success'})
        return redirect(url_for('tasks.tasks_list'))
    
    categories = Category.query.all()
    return render_template('tasks/create.html', categories=categories)

@tasks_bp.route('/<int:task_id>', methods=['GET'])
def view_task(task_id):
    """View task details"""
    task = Task.query.get_or_404(task_id)
    return render_template('tasks/view.html', task=task)

@tasks_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
def edit_task(task_id):
    """Edit an existing task"""
    task = Task.query.get_or_404(task_id)
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        task.title = data.get('title', task.title)
        task.description = data.get('description', task.description)
        task.priority = data.get('priority', task.priority)
        task.status = data.get('status', task.status)
        task.category_id = int(data.get('category_id', task.category_id))
        task.estimated_hours = float(data.get('estimated_hours', task.estimated_hours))
        task.tags = data.get('tags', task.tags)
        
        if data.get('due_date'):
            task.due_date = datetime.fromisoformat(data['due_date'])
        
        if data.get('status') == TaskStatus.COMPLETED.value:
            task.mark_completed()
        
        db.session.commit()
        
        if request.is_json:
            return jsonify({'status': 'success', 'task': task.to_dict()})
        return redirect(url_for('tasks.view_task', task_id=task.id))
    
    categories = Category.query.all()
    return render_template('tasks/edit.html', task=task, categories=categories)

@tasks_bp.route('/<int:task_id>/delete', methods=['POST'])
def delete_task(task_id):
    """Delete a task"""
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    
    if request.is_json:
        return jsonify({'status': 'success'})
    return redirect(url_for('tasks.tasks_list'))

@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Mark task as completed"""
    task = Task.query.get_or_404(task_id)
    task.mark_completed()
    db.session.commit()
    
    return jsonify({'status': 'success', 'task': task.to_dict()})

@tasks_bp.route('/<int:task_id>/move', methods=['POST'])
def move_task(task_id):
    """Move task to different status (for Kanban)"""
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    
    new_status = data.get('status')
    if new_status in [s.value for s in TaskStatus]:
        task.status = new_status
        
        if new_status == TaskStatus.COMPLETED.value:
            task.mark_completed()
        
        db.session.commit()
        return jsonify({'status': 'success', 'task': task.to_dict()})
    
    return jsonify({'status': 'error', 'message': 'Invalid status'}), 400

@tasks_bp.route('/api/search', methods=['GET'])
def search_tasks():
    """Search tasks by title, description, or tags"""
    query = request.args.get('q', '').lower()
    
    tasks = Task.query.filter(
        Task.title.ilike(f'%{query}%') | 
        Task.description.ilike(f'%{query}%') |
        Task.tags.ilike(f'%{query}%')
    ).all()
    
    return jsonify([task.to_dict() for task in tasks])

@tasks_bp.route('/api/by-category/<int:category_id>')
def tasks_by_category(category_id):
    """Get all tasks for a specific category"""
    tasks = Task.query.filter_by(category_id=category_id).all()
    return jsonify([task.to_dict() for task in tasks])