# 🎯 Public Tender Radar - AI-Powered Procurement Platform

A comprehensive full-stack web application that helps companies discover and manage public tenders (licitações) in Brazil. The platform uses AI to match tenders with company profiles, provides intelligent scoring, and offers multi-language support.

![Tech Stack](https://img.shields.io/badge/Stack-FastAPI%20%7C%20React%20%7C%20TypeScript-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Features

### Core Functionality

- **🔍 Intelligent Tender Matching**: AI-powered keyword matching system that automatically finds relevant tenders
- **📊 Smart Scoring**: Machine learning-based adherence score (0-100) for each tender
- **🌐 Multi-language Support**: Full internationalization (Portuguese, English, German)
- **📱 Responsive Design**: Modern, mobile-friendly UI built with Tailwind CSS
- **🔐 Secure Authentication**: JWT-based authentication with password recovery
- **📧 Notification System**: Email, WhatsApp, and Telegram integration ready
- **📄 Document Management**: PDF document processing and extraction
- **🤖 Automated Scraping**: Multi-portal web scraper for tender collection

### Advanced Features

- **Company Management**: Multi-user support with company profiles
- **Keyword Management**: Custom keyword tracking and alerts
- **Tender Actions**: Favorite, archive, ignore, and add notes to tenders
- **Export Functionality**: Export filtered tenders to Excel/CSV
- **Proposal Generator**: AI-powered proposal generation
- **Task Management**: Create tasks and reminders for tenders
- **Audit Logging**: Complete action tracking for compliance

## 🏗️ Architecture

### Backend (FastAPI + Python)

- **Framework**: FastAPI with async/await support
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with password hashing (bcrypt)
- **AI Integration**: Custom adherence scoring algorithm
- **Scraping**: Multi-threaded web scraping with Playwright
- **API**: RESTful API with comprehensive error handling

### Frontend (React + TypeScript)

- **Framework**: React 18 with TypeScript
- **Styling**: Tailwind CSS for modern, responsive design
- **State Management**: React Context API for global state
- **Routing**: React Router v6 with protected routes
- **HTTP Client**: Axios with interceptors
- **Internationalization**: Custom i18n system with localStorage persistence

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- MySQL 8.0+
- Git

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/tender-radar.git
cd tender-radar
```

2. **Backend Setup**

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

3. **Database Configuration**

```bash
# Create a .env file in the backend directory
cd backend
cp .env.example .env

# Edit .env with your database credentials
# Windows (PowerShell)
notepad .env

# Linux/Mac
nano .env
```

**Required environment variables:**

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=radar_db
DB_PORT=3306
SECRET_KEY=your-secret-key-here
```

4. **Run Database Migrations**

```bash
python migrate_simple.py
python migrate_tenders_matches.py
```

5. **Start Backend Server**

```bash
uvicorn main:app --reload --port 8000
```

6. **Frontend Setup**

```bash
cd ../frontend
npm install
```

7. **Start Frontend Development Server**

```bash
npm start
```

The application will be available at `http://localhost:3000`

## 📁 Project Structure

```
tender-radar/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── models.py              # SQLAlchemy database models
│   ├── schemas.py             # Pydantic schemas for validation
│   ├── database.py            # Database connection configuration
│   ├── routes/                # API route handlers
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── keywords.py       # Keyword management
│   │   ├── licitacoes.py     # Tender operations
│   │   ├── matches.py        # Tender matching
│   │   └── ...
│   ├── services/              # Business logic services
│   │   ├── ai/               # AI scoring algorithms
│   │   ├── scraper/          # Web scraping services
│   │   └── notifications/    # Notification services
│   └── utils/                # Utility functions
│
├── frontend/
│   ├── src/
│   │   ├── pages/            # React page components
│   │   ├── components/       # Reusable components
│   │   ├── contexts/        # React Context providers
│   │   ├── api/             # API client functions
│   │   └── types/           # TypeScript type definitions
│   └── public/              # Static assets
│
└── README.md
```

## 🔧 Configuration

### Environment Variables

**Backend (.env)**
Copy `backend/.env.example` to `backend/.env` and fill in your values:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=radar_db
DB_PORT=3306
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Frontend**
The frontend API base URL is configured in `frontend/src/api/axios.ts`. Update it if your backend runs on a different port or host.

### Database Setup

1. Create MySQL database:

```sql
CREATE DATABASE radar_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Run migrations:

```bash
cd backend
python migrate_simple.py
python migrate_tenders_matches.py
```

## 🎯 Key Features Explained

### 1. Intelligent Matching System

The platform uses keyword-based matching to find relevant tenders. Users can add custom keywords, and the system automatically matches them against new tenders from multiple sources. The matching algorithm considers:

- Exact keyword matches
- Partial matches and synonyms
- Contextual relevance
- Historical match patterns

### 2. AI Adherence Scoring

Each tender receives a score (0-100) based on:

- Keyword match frequency and relevance
- Company profile compatibility (CNAE codes, business description)
- Tender category alignment
- Historical success patterns
- Value and location factors

### 3. Multi-Portal Scraping

The scraper supports multiple Brazilian tender portals:

- **PNCP** (Portal Nacional de Contratações Públicas) - National public procurement portal
- **ComprasNet** - Federal government procurement portal
- Extensible architecture for custom portal integrations

### 4. Internationalization

Full i18n support with:

- Portuguese (default)
- English
- German
- Easy to add more languages via `LanguageContext.tsx`

### 5. User Actions

Users can interact with tenders through:

- **Favorites**: Mark important tenders
- **Archive**: Organize completed tenders
- **Ignore**: Filter out irrelevant tenders
- **Notes**: Add custom annotations

### 6. Export & Reporting

Export filtered tenders to:

- Excel (.xlsx)
- CSV
- PDF reports (planned)

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest tests/
```

### Frontend Tests

```bash
cd frontend
npm test
```

## 📦 Deployment

### Backend Deployment

1. Set up a production MySQL database
2. Configure environment variables
3. Run migrations
4. Use a production ASGI server (e.g., Gunicorn with Uvicorn workers)

```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend Deployment

Build the production bundle:

```bash
cd frontend
npm run build
```

Deploy the `build/` directory to your hosting service (Vercel, Netlify, AWS S3, etc.)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🛠️ Tech Stack Details

### Backend Technologies

- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: Powerful ORM for database operations
- **Pydantic**: Data validation using Python type annotations
- **PyJWT**: JSON Web Token implementation for authentication
- **Playwright**: Browser automation for web scraping
- **Bcrypt**: Password hashing for security
- **MySQL**: Relational database management system

### Frontend Technologies

- **React 18**: UI library with hooks and context API
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **React Router**: Declarative routing for React
- **Axios**: Promise-based HTTP client
- **React Icons**: Popular icon library

## 📊 Database Schema

The application uses a relational database with the following main entities:

- **Users**: User accounts with authentication
- **Companies**: Company profiles with CNAE codes
- **Keywords**: Searchable keywords for matching
- **Tenders**: Public tender information
- **Matches**: Tender-keyword matches
- **UserTenderActions**: User interactions (favorite, archive, ignore)
- **TenderScores**: AI-calculated adherence scores
- **Notifications**: User notifications
- **Tasks**: Tender-related tasks and reminders
- **Proposals**: Generated proposals
- **Documents**: PDF documents and attachments

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- CORS configuration
- SQL injection prevention (SQLAlchemy ORM)
- Input validation with Pydantic
- Environment variable management

## 📈 Performance Optimizations

- Database indexing on frequently queried columns
- Async/await for non-blocking operations
- Efficient query patterns with SQLAlchemy
- React component memoization
- Lazy loading for routes
- Optimized bundle size

## 👨‍💻 Author

Built as a portfolio project demonstrating:

- Full-stack development skills (Python, TypeScript, React)
- Modern web technologies and best practices
- AI/ML integration for intelligent matching
- Internationalization (i18n) implementation
- Clean code architecture and design patterns
- RESTful API design
- Database design and optimization
- Web scraping and automation
- Responsive UI/UX design

## 🙏 Acknowledgments

- **FastAPI** team for the excellent async framework
- **React** team for the amazing frontend library
- **Tailwind CSS** for the utility-first CSS framework
- All open-source contributors whose packages made this possible

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Note**: This is a portfolio project. For production use, ensure proper security measures, error handling, testing, and monitoring are in place.
