"""
Flashcard route handler with spaced repetition system
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.flashcard import Flashcard, FlashcardDeck, FlashcardReview, CardType, ReviewDifficulty
from database import db
from datetime import datetime

flashcards_bp = Blueprint('flashcards', __name__, url_prefix='/flashcards')

@flashcards_bp.route('/')
def flashcards_index():
    """List all flashcard decks"""
    decks = FlashcardDeck.query.all()
    
    deck_stats = []
    for deck in decks:
        total_cards = deck.flashcards.count()
        due_cards = deck.flashcards.filter(Flashcard.next_review <= datetime.utcnow()).count()
        
        deck_stats.append({
            'deck': deck,
            'total_cards': total_cards,
            'due_cards': due_cards,
        })
    
    return render_template('flashcards/decks.html', deck_stats=deck_stats)

@flashcards_bp.route('/deck/create', methods=['GET', 'POST'])
def create_deck():
    """Create a new flashcard deck"""
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        deck = FlashcardDeck(
            name=data.get('name'),
            description=data.get('description'),
            color=data.get('color', '#3B82F6'),
        )
        
        db.session.add(deck)
        db.session.commit()
        
        if request.is_json:
            return jsonify({'status': 'success', 'deck': deck.to_dict()})
        return redirect(url_for('flashcards.view_deck', deck_id=deck.id))
    
    return render_template('flashcards/create_deck.html')

@flashcards_bp.route('/deck/<int:deck_id>')
def view_deck(deck_id):
    """View flashcards in a deck"""
    deck = FlashcardDeck.query.get_or_404(deck_id)
    cards = Flashcard.query.filter_by(deck_id=deck_id).all()
    
    due_count = sum(1 for card in cards if card.is_due())
    
    return render_template('flashcards/deck_view.html', deck=deck, cards=cards, due_count=due_count)

@flashcards_bp.route('/card/create', methods=['POST'])
def create_card():
    """Create a new flashcard"""
    data = request.get_json()
    
    card = Flashcard(
        deck_id=int(data.get('deck_id')),
        card_type=data.get('card_type', CardType.BASIC.value),
        front=data.get('front'),
        back=data.get('back'),
        cloze_text=data.get('cloze_text'),
    )
    
    db.session.add(card)
    db.session.commit()
    
    return jsonify({'status': 'success', 'card': card.to_dict()})

@flashcards_bp.route('/card/<int:card_id>/edit', methods=['POST'])
def edit_card(card_id):
    """Edit a flashcard"""
    card = Flashcard.query.get_or_404(card_id)
    data = request.get_json()
    
    card.front = data.get('front', card.front)
    card.back = data.get('back', card.back)
    card.card_type = data.get('card_type', card.card_type)
    card.cloze_text = data.get('cloze_text', card.cloze_text)
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'card': card.to_dict()})

@flashcards_bp.route('/card/<int:card_id>/delete', methods=['POST'])
def delete_card(card_id):
    """Delete a flashcard"""
    card = Flashcard.query.get_or_404(card_id)
    db.session.delete(card)
    db.session.commit()
    
    return jsonify({'status': 'success'})

@flashcards_bp.route('/review/<int:deck_id>')
def review_deck(deck_id):
    """Start review session for a deck"""
    deck = FlashcardDeck.query.get_or_404(deck_id)
    
    # Get due cards
    due_cards = Flashcard.query.filter_by(deck_id=deck_id).filter(
        Flashcard.next_review <= datetime.utcnow()
    ).all()
    
    if not due_cards:
        # If no due cards, get some random cards for review
        due_cards = Flashcard.query.filter_by(deck_id=deck_id).limit(5).all()
    
    return render_template('flashcards/review.html', deck=deck, cards=due_cards)

@flashcards_bp.route('/card/<int:card_id>/review', methods=['POST'])
def submit_review(card_id):
    """Submit a review for a flashcard"""
    card = Flashcard.query.get_or_404(card_id)
    data = request.get_json()
    
    difficulty = data.get('difficulty')
    time_taken = data.get('time_taken_seconds', 0)
    
    if difficulty not in [d.value for d in ReviewDifficulty]:
        return jsonify({'status': 'error', 'message': 'Invalid difficulty'}), 400
    
    # Create review record
    review = FlashcardReview(
        flashcard_id=card_id,
        difficulty=difficulty,
        time_taken_seconds=time_taken,
    )
    
    db.session.add(review)
    
    # Update card's spaced repetition
    card.update_spaced_repetition(difficulty)
    
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'card': card.to_dict(),
        'review': review.to_dict(),
    })

@flashcards_bp.route('/api/due-cards')
def get_due_cards():
    """Get all cards due for review across all decks"""
    due_cards = Flashcard.query.filter(
        Flashcard.next_review <= datetime.utcnow()
    ).all()
    
    decks = {}
    for card in due_cards:
        deck_id = card.deck_id
        if deck_id not in decks:
            decks[deck_id] = {
                'deck': card.deck.to_dict(),
                'cards': []
            }
        decks[deck_id]['cards'].append(card.to_dict())
    
    return jsonify(list(decks.values()))

@flashcards_bp.route('/api/statistics/<int:deck_id>')
def deck_statistics(deck_id):
    """Get statistics for a deck"""
    deck = FlashcardDeck.query.get_or_404(deck_id)
    cards = Flashcard.query.filter_by(deck_id=deck_id).all()
    
    total_cards = len(cards)
    due_cards = sum(1 for card in cards if card.is_due())
    total_reviews = sum(card.total_reviews for card in cards)
    avg_ease = sum(card.ease_factor for card in cards) / len(cards) if cards else 0
    
    return jsonify({
        'total_cards': total_cards,
        'due_cards': due_cards,
        'total_reviews': total_reviews,
        'average_ease_factor': avg_ease,
    })