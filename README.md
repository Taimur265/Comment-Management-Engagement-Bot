# Comment Management & Engagement Bot

Automate comment moderation, responses, and engagement tracking for YouTube.

## Features

- **Sentiment Analysis**: Analyze incoming comments using NLP models
- **Auto-Reply Templates**: Create templates with AI personalization for common questions
- **Toxic/Spam Filtering**: Automatically detect and hide toxic or spam comments
- **Engagement Metrics**: Track response rate, sentiment trends, and more per video
- **Priority Inbox**: Highlight high-value comments from verified users and potential collaborations
- **Bulk Actions**: Efficiently manage comments with batch operations

## Tech Stack

### Backend
- **Python 3.10+**
- **FastAPI** - Modern async web framework
- **SQLAlchemy** - Async ORM for database operations
- **YouTube Data API v3** - YouTube integration
- **Transformers/PyTorch** - NLP sentiment analysis
- **Detoxify** - Toxic content detection

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Fast build tool
- **Tailwind CSS** - Utility-first CSS
- **Chart.js** - Data visualization
- **Zustand** - State management

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- YouTube API credentials (from Google Cloud Console)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run the backend server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

4. Open http://localhost:3000 in your browser

## YouTube API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable YouTube Data API v3
4. Create credentials:
   - **API Key**: For public data access
   - **OAuth 2.0 Client ID**: For authenticated operations (posting replies)
5. Configure OAuth consent screen
6. Add authorized redirect URI: `http://localhost:8000/api/auth/callback`

## Usage

### Getting Started

1. Register an account or login
2. Connect your YouTube account (Settings > YouTube Connection)
3. Add videos to monitor (Videos > Add Video)
4. Fetch comments for your videos
5. Create reply templates (Templates)
6. Start managing comments!

### Dashboard

View key metrics at a glance:
- Today's comment count
- Pending comments
- Response rate
- Average sentiment
- 7-day trends

### Comments Management

Filter and manage comments:
- Filter by status, sentiment, toxicity, spam
- Search comments
- Bulk approve/hide
- Reply with templates

### Priority Inbox

Focus on important comments:
- Verified users
- Collaboration requests
- High-engagement questions

### Templates

Create auto-reply templates:
- Keyword matching
- Sentiment-based matching
- AI personalization with `{author_name}` placeholder

### Bulk Actions

Efficient moderation:
- Hide all toxic comments
- Hide all spam
- Process auto-replies
- Approve pending comments

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

```
POST /api/auth/register - Register new user
POST /api/auth/token - Login
GET  /api/auth/me - Get current user

GET  /api/videos - List videos
POST /api/videos - Add video to monitor
POST /api/videos/{id}/fetch-comments - Fetch new comments

GET  /api/comments - List comments with filters
GET  /api/comments/priority-inbox - High priority comments
POST /api/comments/{id}/reply - Post reply
POST /api/comments/{id}/hide - Hide comment

GET  /api/templates - List templates
POST /api/templates - Create template
POST /api/templates/defaults - Create default templates

GET  /api/metrics/dashboard - Dashboard stats
GET  /api/metrics/summary - Period summary

POST /api/bulk/action - Bulk comment action
POST /api/bulk/hide-toxic - Hide all toxic
POST /api/bulk/auto-reply - Process auto-replies
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/           # API route handlers
│   │   ├── core/          # Config, security, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── main.py        # FastAPI application
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── api/           # API client
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── store/         # Zustand store
│   │   ├── types/         # TypeScript types
│   │   └── App.tsx        # Main app component
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

## Configuration

### Sentiment Analysis

The bot uses `cardiffnlp/twitter-roberta-base-sentiment-latest` by default. You can configure:

- `SENTIMENT_MODEL`: HuggingFace model name
- `TOXIC_THRESHOLD`: Score above which comments are marked toxic (0-1)
- `SPAM_THRESHOLD`: Score above which comments are marked spam (0-1)

### Auto-Reply

Configure automatic reply behavior:

- `AUTO_REPLY_ENABLED`: Enable/disable auto-replies
- `AUTO_REPLY_DELAY_SECONDS`: Delay before sending auto-reply

## Docker Deployment

Run the entire stack with Docker:

```bash
docker-compose up -d
```

This will start:
- Backend API on port 8000
- Frontend on port 3000
- Redis for caching

## Development

### Running Tests

```bash
cd backend
pytest
```

### Database Migrations

The app uses SQLAlchemy with automatic table creation. For migrations, you can use Alembic:

```bash
alembic init alembic
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Production Deployment

### Backend

1. Use a production database (PostgreSQL recommended)
2. Set strong `SECRET_KEY`
3. Configure CORS for your domain
4. Use gunicorn or uvicorn with workers:
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend

1. Build for production:
```bash
npm run build
```

2. Serve the `dist` folder with nginx or similar

## License

MIT License

## Support

For issues and feature requests, please open an issue on GitHub.
