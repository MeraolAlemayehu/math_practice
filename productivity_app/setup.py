#!/usr/bin/env python3
"""
Quick setup script for Productivity Dashboard
Initializes the database with sample data
"""

import sys
import os
from datetime import datetime, timedelta, date

# Add the app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models.category import Category
from models.task import Task, TaskStatus, TaskPriority
from models.schedule import Schedule
from models.flashcard import FlashcardDeck, Flashcard, CardType
from models.productivity import ProductivityLog, StudySession

def initialize_sample_data():
    """Initialize database with sample data"""
    
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        print("✓ Database created")
        
        # Create categories
        categories = {
            'german': Category(name='German', color='#3B82F6', icon='🇩🇪'),
            'thesis': Category(name='Thesis', color='#8B5CF6', icon='📚'),
            'english': Category(name='English', color='#10B981', icon='🇬🇧'),
            'personal': Category(name='Personal', color='#F59E0B', icon='👤'),
            'break': Category(name='Break', color='#EC4899', icon='☕'),
            'relationship': Category(name='Relationship', color='#06B6D4', icon='💝'),
        }
        
        for cat in categories.values():
            db.session.add(cat)
        
        db.session.commit()
        print("✓ Categories created")
        
        # Create sample tasks
        today = date.today()
        sample_tasks = [
            Task(
                title='Review German vocab',
                description='Study 20 new German words for exam',
                category_id=categories['german'].id,
                priority=TaskPriority.HIGH.value,
                status=TaskStatus.TODO.value,
                due_date=datetime.combine(today, datetime.min.time()) + timedelta(days=1),
                estimated_hours=1.5,
                tags='vocabulary,german,learning'
            ),
            Task(
                title='Complete thesis chapter 3',
                description='Write and edit chapter 3 of thesis',
                category_id=categories['thesis'].id,
                priority=TaskPriority.URGENT.value,
                status=TaskStatus.IN_PROGRESS.value,
                due_date=datetime.combine(today, datetime.min.time()) + timedelta(days=7),
                estimated_hours=8.0,
                tags='thesis,writing'
            ),
            Task(
                title='Practice English listening',
                description='Listen to 30 minutes of English podcasts',
                category_id=categories['english'].id,
                priority=TaskPriority.MEDIUM.value,
                status=TaskStatus.TODO.value,
                due_date=datetime.combine(today, datetime.min.time()),
                estimated_hours=0.5,
                tags='english,listening'
            ),
            Task(
                title='Code review for experiment',
                description='Review and fix code for thesis experiment',
                category_id=categories['thesis'].id,
                priority=TaskPriority.HIGH.value,
                status=TaskStatus.TODO.value,
                due_date=datetime.combine(today, datetime.min.time()) + timedelta(days=3),
                estimated_hours=3.0,
                tags='thesis,coding'
            ),
            Task(
                title='Schedule meeting with advisor',
                description='Book a meeting with thesis advisor',
                category_id=categories['personal'].id,
                priority=TaskPriority.MEDIUM.value,
                status=TaskStatus.TODO.value,
                due_date=datetime.combine(today, datetime.min.time()) + timedelta(days=2),
                estimated_hours=0.25,
                tags='personal,meeting'
            ),
        ]
        
        for task in sample_tasks:
            db.session.add(task)
        
        db.session.commit()
        print("✓ Sample tasks created")
        
        # Create sample schedule
        schedule_items = [
            ('German Study', 'monday', '08:00', '10:00', categories['german'].id),
            ('Thesis Work', 'monday', '10:00', '13:00', categories['thesis'].id),
            ('Break', 'monday', '13:00', '14:00', categories['break'].id),
            ('English Study', 'tuesday', '09:00', '11:00', categories['english'].id),
            ('Thesis Work', 'tuesday', '14:00', '17:00', categories['thesis'].id),
            ('German Study', 'wednesday', '08:00', '10:00', categories['german'].id),
            ('Code Session', 'wednesday', '14:00', '17:00', categories['thesis'].id),
        ]
        
        for title, day, start, end, cat_id in schedule_items:
            start_time = datetime.strptime(start, '%H:%M')
            end_time = datetime.strptime(end, '%H:%M')
            duration = int((end_time - start_time).total_seconds() / 60)
            
            schedule = Schedule(
                title=title,
                day_of_week=day,
                start_time=start,
                end_time=end,
                duration_minutes=duration,
                category_id=cat_id
            )
            db.session.add(schedule)
        
        db.session.commit()
        print("✓ Sample schedule created")
        
        # Create sample flashcard deck
        deck = FlashcardDeck(
            name='German A1',
            description='Beginner German vocabulary and phrases',
            color='#3B82F6'
        )
        db.session.add(deck)
        db.session.flush()
        
        # Add sample flashcards
        sample_cards = [
            ('Guten Morgen', 'Good morning', CardType.BASIC.value),
            ('Ich heiße...', 'My name is...', CardType.BASIC.value),
            ('Wie geht es dir?', 'How are you?', CardType.BASIC.value),
            ('Danke', 'Thank you', CardType.BASIC.value),
            ('Bitte', 'Please', CardType.BASIC.value),
        ]
        
        for front, back, card_type in sample_cards:
            card = Flashcard(
                deck_id=deck.id,
                card_type=card_type,
                front=front,
                back=back,
                next_review=datetime.utcnow()
            )
            db.session.add(card)
        
        db.session.commit()
        print("✓ Sample flashcards created")
        
        # Create sample productivity logs
        for i in range(7):
            log_date = date.today() - timedelta(days=7-i)
            log = ProductivityLog(
                date=log_date,
                german_hours=2.0 + (i % 3) * 0.5,
                thesis_hours=3.5 + (i % 2),
                english_hours=2.0 + (i % 2) * 0.5,
                personal_hours=1.0,
                tasks_completed=2 + (i % 3),
                flashcards_reviewed=10 + (i % 8),
                streak_days=i+1,
            )
            log.calculate_productivity_score()
            db.session.add(log)
        
        db.session.commit()
        print("✓ Sample productivity logs created")
        
        print("\n✅ Database initialized successfully!")
        print("\n📊 Your Productivity Dashboard is ready!")
        print("Run: python app.py")
        print("Visit: http://localhost:5000")

if __name__ == '__main__':
    print("🚀 Initializing Productivity Dashboard...\n")
    initialize_sample_data()