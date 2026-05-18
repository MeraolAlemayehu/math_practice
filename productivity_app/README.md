# Productivity Dashboard - Full-Stack Web Application

A beautiful, modern offline-first productivity dashboard combining the best features of Trello, Notion, and spaced-repetition flashcard systems. Built specifically for managing intensive study schedules, thesis work, and personal productivity.

## 🎯 Features

### Dashboard
- **Real-time Overview**: See your entire day at a glance
- **Progress Tracking**: Monitor study hours, tasks completed, and productivity streaks
- **Weekly Breakdown**: Visualize study hours across German, Thesis, and English categories
- **Productivity Metrics**: Track completion rates, focus levels, and overall consistency

### Task Management
- **Kanban Board**: Drag-and-drop task organization (To Do, In Progress, Completed, Delayed)
- **Advanced Filtering**: Filter by category, priority, due date
- **Quick Input**: Create tasks with natural language (@category #priority)
- **Recurring Tasks**: Set up repeating tasks automatically
- **Estimated Hours**: Track time commitment for each task

### Weekly Schedule
- **Timetable View**: Visual weekly schedule similar to Google Calendar
- **Color-Coded Categories**: German, Thesis, English, Personal, Break, Relationship
- **Session Tracking**: Log completed sessions and mark as done
- **Drag-and-Drop Planning**: Easy reorganization of time blocks

### Flashcard System
- **Spaced Repetition**: SM-2 algorithm for optimal learning
- **Multiple Card Types**: Basic Q/A, Cloze deletion, Vocabulary
- **Review Queue**: Daily review system based on card difficulty
- **Deck Organization**: Organize cards by subject (German, English, Thesis)
- **Statistics**: Track learning progress and memory strength

### Thesis Management
- **Goal Tracking**: Monitor thesis milestones and chapters
- **Research Tasks**: Organize research and coding tasks
- **Code Sessions**: Log coding progress and lines of code
- **Literature Review**: Track papers and key points
- **Progress Visualization**: See overall thesis completion percentage

### Analytics & Insights
- **Productivity Charts**: Track daily, weekly, and monthly trends
- **Study Hour Breakdown**: Visual breakdown by category
- **Task Completion Trends**: Monitor task creation vs completion
- **Productivity Scores**: Calculate and track daily consistency
- **Heatmap Calendar**: Visualize productivity over the year

## 📋 Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Templating**: Jinja2
- **Styling**: TailwindCSS-inspired custom CSS with dark mode
- **No Authentication**: Runs locally, no login needed
- **No External APIs**: Fully offline-capable

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Step 1: Install Dependencies

```bash
cd productivity_app
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Step 3: Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
productivity_app/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
│
├── database/
│   └── __init__.py                # Database configuration
│
├── models/
│   ├── category.py                # Category model
│   ├── task.py                    # Task model with Kanban support
│   ├── schedule.py                # Weekly schedule model
│   ├── flashcard.py               # Flashcard with spaced repetition
│   ├── thesis.py                  # Thesis management models
│   └── productivity.py             # Analytics and tracking models
│
├── routes/
│   ├── dashboard.py               # Dashboard routes
│   ├── tasks.py                   # Task management routes
│   ├── schedule.py                # Schedule routes
│   ├── flashcards.py              # Flashcard routes
│   ├── thesis.py                  # Thesis routes
│   ├── analytics.py               # Analytics routes
│   └── api.py                     # API endpoints
│
├── static/
│   ├── css/
│   │   └── main.css               # Main stylesheet
│   ├── js/
│   │   └── app.js                 # Main JavaScript
│   └── img/                       # Images (if any)
│
├── templates/
│   ├── base.html                  # Base template with navigation
│   ├── dashboard.html             # Dashboard view
│   ├── tasks/
│   │   ├── board.html             # Kanban board
│   │   ├── create.html            # Create task form
│   │   ├── edit.html              # Edit task form
│   │   └── view.html              # Task details
│   ├── schedule/
│   │   ├── weekly.html            # Weekly timetable
│   │   ├── create.html            # Create schedule
│   │   └── edit.html              # Edit schedule
│   ├── flashcards/
│   │   ├── decks.html             # Deck list
│   │   ├── deck_view.html         # Cards in deck
│   │   ├── review.html            # Review session
│   │   └── create_deck.html       # Create deck
│   ├── thesis/
│   │   └── dashboard.html         # Thesis workspace
│   └── analytics/
│       ├── dashboard.html         # Analytics overview
│       ├── weekly.html            # Weekly report
│       └── heatmap.html           # Productivity heatmap
│
└── productivity.db                # SQLite database (auto-created)
```

## 🎓 Usage Guide

### Dashboard
- **Quick Overview**: See today's tasks, upcoming deadlines, and study hours
- **Progress Monitoring**: Track streaks and weekly goals
- **Quick Task Input**: Use the bottom bar to quickly add tasks

### Task Management
1. Click "Tasks" in the sidebar
2. Create a new task using "+ New Task" or the quick input
3. Drag cards between columns to change status
4. Click tasks to view details and edit

### Weekly Schedule
1. Click "Schedule" in the sidebar
2. View your entire week at a glance
3. Add new time blocks for study sessions
4. Mark completed sessions
5. See your category breakdown (German, Thesis, English)

### Flashcards
1. Click "Flashcards" in the sidebar
2. Create a new deck (e.g., "German Vocabulary")
3. Add cards to your deck
4. Click "Review" to start a study session
5. Rate card difficulty (Easy, Medium, Hard)
6. The system automatically schedules next review

### Thesis Management
1. Click "Thesis" in the sidebar
2. Create goals (chapters, experiments, milestones)
3. Add research tasks
4. Log coding sessions with progress notes
5. Track literature review progress
6. Monitor overall thesis completion

### Analytics
1. Click "Analytics" in the sidebar
2. View productivity trends
3. See study hour breakdown by category
4. Monitor task completion rates
5. Check your productivity score
6. View heatmap of consistent days

## ⌨️ Keyboard Shortcuts

- **Ctrl/Cmd + K**: Open search
- **Ctrl/Cmd + Enter**: Save/Submit form
- **Escape**: Close modals/overlays

## 📊 Weekly Study Goals

The app is configured for:
- **German**: 14 hours/week (2 hours/day)
- **Thesis**: 24 hours/week (3.4 hours/day)
- **English**: 16 hours/week (2.3 hours/day)

These can be customized in `models/productivity.py`

## 🎨 Customization

### Change Colors
Edit the `:root` CSS variables in `static/css/main.css`:
```css
:root {
    --primary: #3B82F6;        /* Primary blue */
    --secondary: #8B5CF6;      /* Purple accent */
    --accent: #10B981;         /* Green accent */
}
```

### Change Study Categories
Edit `database/__init__.py` in `initialize_default_data()`:
```python
default_categories = [
    {'name': 'Your Category', 'color': '#COLOR', 'icon': '📌'},
]
```

### Adjust Pomodoro Timer
Edit `static/js/app.js`:
```javascript
Pomodoro.workDuration = 25 * 60;    // Work session length
Pomodoro.breakDuration = 5 * 60;    // Break length
```

## 💾 Database

The application uses SQLite, which automatically creates a `productivity.db` file on first run.

### Backup Your Data
```bash
cp productivity.db productivity.db.backup
```

### Reset Database
```bash
rm productivity.db
```

Then restart the application to create a fresh database.

## 🚨 Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify `app.py`:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)  # Change port here
```

### Database Errors
1. Delete `productivity.db`
2. Restart the application
3. Fresh database will be created

### Styling Issues
Clear your browser cache (Ctrl+Shift+Delete) and refresh

## 🌐 Offline Usage

This application runs entirely locally with no internet required:
- ✅ All data stored locally in SQLite
- ✅ No cloud sync
- ✅ No account needed
- ✅ No external API calls
- ✅ Works completely offline

## 📝 Example Data

To add example data, navigate to:
- Dashboard: Shows sample tasks and schedules
- Tasks: Pre-created categories (German, Thesis, English, Personal)
- Schedule: Add sessions from the Create Schedule page
- Flashcards: Create decks and add cards

## 🎯 Future Enhancements

- [ ] Export/import functionality
- [ ] Data backup and restore
- [ ] Habit tracker integration
- [ ] Focus mode (distraction blocker)
- [ ] PDF export for reports
- [ ] Mobile app version
- [ ] Sync across devices (optional)

## 📄 License

Free to use and modify for personal use.

## 🤝 Contributing

Feel free to fork, modify, and improve this application for your needs!

## 💡 Tips for Success

1. **Daily Review**: Spend 5 minutes each morning planning your day
2. **Consistent Tracking**: Log study sessions as you complete them
3. **Weekly Review**: Use analytics to track trends and adjust goals
4. **Flashcard Discipline**: Review due cards every day for best retention
5. **Break Down Goals**: Create smaller tasks from larger thesis chapters
6. **Use Categories**: Consistently use categories to track time by subject

---

Built with ❤️ for focused, productive learning and work.

**Questions or suggestions?** Review the code, it's fully commented and easy to understand!