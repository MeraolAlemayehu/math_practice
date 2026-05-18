"""
Flashcard model with spaced repetition system
Supports multiple card types, decks, and review tracking
"""

from database import db
from datetime import datetime, timedelta
from enum import Enum

class CardType(str, Enum):
    """Flashcard type enumeration"""
    BASIC = "basic"
    CLOZE = "cloze"
    VOCABULARY = "vocabulary"

class ReviewDifficulty(str, Enum):
    """Review difficulty enumeration"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"

class FlashcardDeck(db.Model):
    """Deck model for organizing flashcards"""
    __tablename__ = 'flashcard_decks'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    color = db.Column(db.String(7), nullable=False, default='#3B82F6')
    
    # Metadata
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    flashcards = db.relationship('Flashcard', backref='deck', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<FlashcardDeck {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'color': self.color,
            'card_count': self.flashcards.count(),
            'created_at': self.created_at.isoformat(),
        }

class Flashcard(db.Model):
    """Flashcard model with spaced repetition tracking"""
    __tablename__ = 'flashcards'
    
    id = db.Column(db.Integer, primary_key=True)
    deck_id = db.Column(db.Integer, db.ForeignKey('flashcard_decks.id'), nullable=False)
    
    # Card content
    card_type = db.Column(db.String(20), nullable=False, default=CardType.BASIC.value)
    front = db.Column(db.Text, nullable=False)  # Question or prompt
    back = db.Column(db.Text, nullable=False)   # Answer
    cloze_text = db.Column(db.Text, nullable=True)  # For cloze deletion cards
    
    # Spaced repetition tracking
    ease_factor = db.Column(db.Float, nullable=False, default=2.5)  # Ease factor (SM-2)
    interval = db.Column(db.Integer, nullable=False, default=1)  # Days between reviews
    next_review = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    repetitions = db.Column(db.Integer, nullable=False, default=0)
    
    # Statistics
    total_reviews = db.Column(db.Integer, nullable=False, default=0)
    easy_count = db.Column(db.Integer, nullable=False, default=0)
    medium_count = db.Column(db.Integer, nullable=False, default=0)
    hard_count = db.Column(db.Integer, nullable=False, default=0)
    
    # Metadata
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_reviewed = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    reviews = db.relationship('FlashcardReview', backref='flashcard', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Flashcard {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'deck_id': self.deck_id,
            'card_type': self.card_type,
            'front': self.front,
            'back': self.back,
            'ease_factor': self.ease_factor,
            'interval': self.interval,
            'next_review': self.next_review.isoformat(),
            'repetitions': self.repetitions,
            'total_reviews': self.total_reviews,
            'created_at': self.created_at.isoformat(),
        }
    
    def is_due(self):
        """Check if card is due for review"""
        return datetime.utcnow() >= self.next_review
    
    def update_spaced_repetition(self, difficulty):
        """Update spaced repetition parameters using SM-2 algorithm"""
        self.total_reviews += 1
        self.last_reviewed = datetime.utcnow()
        
        # Update difficulty counts
        if difficulty == ReviewDifficulty.EASY.value:
            self.easy_count += 1
        elif difficulty == ReviewDifficulty.MEDIUM.value:
            self.medium_count += 1
        else:
            self.hard_count += 1
        
        # SM-2 algorithm
        if difficulty == ReviewDifficulty.HARD.value:
            self.repetitions = 0
            self.interval = 1
        else:
            self.repetitions += 1
            if self.repetitions == 1:
                self.interval = 1
            elif self.repetitions == 2:
                self.interval = 3
            else:
                self.interval = int(self.interval * self.ease_factor)
        
        # Update ease factor
        quality = 4 if difficulty == ReviewDifficulty.EASY.value else (3 if difficulty == ReviewDifficulty.MEDIUM.value else 2)
        self.ease_factor = max(1.3, self.ease_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        
        # Set next review date
        self.next_review = datetime.utcnow() + timedelta(days=self.interval)

class FlashcardReview(db.Model):
    """Tracks individual flashcard reviews"""
    __tablename__ = 'flashcard_reviews'
    
    id = db.Column(db.Integer, primary_key=True)
    flashcard_id = db.Column(db.Integer, db.ForeignKey('flashcards.id'), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)
    time_taken_seconds = db.Column(db.Integer, nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<FlashcardReview {self.flashcard_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'flashcard_id': self.flashcard_id,
            'difficulty': self.difficulty,
            'time_taken_seconds': self.time_taken_seconds,
            'reviewed_at': self.reviewed_at.isoformat(),
        }