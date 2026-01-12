# 🎯 Public Tender Radar - AI-Powered Procurement Platform

A comprehensive full-stack web application that helps companies discover and manage public tenders (licitações) in Brazil. The platform uses AI to match tenders with company profiles, provides intelligent scoring, and offers multi-language support.

![Tech Stack](https://img.shields.io/badge/Stack-FastAPI%20%7C%20React%20%7C%20TypeScript-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Overview

This project demonstrates a production-ready procurement management system built with modern web technologies. It showcases:

- **Full-stack development** with Python (FastAPI) and React (TypeScript)
- **AI/ML integration** for intelligent tender matching and scoring
- **Web scraping** capabilities with multi-portal support
- **Internationalization** (i18n) with 3 languages
- **Security best practices** with JWT authentication and password hashing
- **Scalable architecture** with clean code separation and modular design

## ✨ Key Features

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
- **Scraping**: Multi-threaded web scraping with Playwright (Windows-compatible)
- **API**: RESTful API with comprehensive error handling
- **Security**: Environment-based configuration, CORS protection, input validation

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

Create a `.env` file in the `backend` directory:

```env
# Database Configuration
DB_HOST=localhost
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_NAME=radar_db
DB_PORT=3306

# Security - REQUIRED in production!
JWT_SECRET=your-very-secure-secret-key-here-minimum-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Configuration (comma-separated for multiple origins)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# Frontend URL for password recovery emails
FRONTEND_URL=http://localhost:3000
```

**⚠️ Security Note:** Never commit the `.env` file to version control. The `.gitignore` file is configured to exclude it.

4. **Database Setup**

```sql
CREATE DATABASE radar_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

5. **Start Backend Server**

```bash
cd backend
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

6. **Frontend Setup**

```bash
cd frontend
npm install
```

7. **Frontend Configuration (Optional)**

Create a `.env` file in the `frontend` directory for production:

```env
REACT_APP_API_BASE_URL=http://localhost:8000
```

8. **Start Frontend Development Server**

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
│   ├── dependencies.py        # FastAPI dependencies (auth, DB)
│   ├── routes/                # API route handlers
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── keywords.py       # Keyword management
│   │   ├── licitacoes.py     # Tender operations
│   │   ├── matches.py        # Tender matching
│   │   ├── dashboard.py      # Dashboard statistics
│   │   └── ...               # Other route modules
│   ├── services/              # Business logic services
│   │   ├── ai/               # AI scoring algorithms
│   │   ├── scraper/          # Web scraping services
│   │   │   ├── pncp_scraper.py
│   │   │   ├── multi_portal.py
│   │   │   └── portal_base.py
│   │   └── notifications/    # Notification services
│   ├── utils/                # Utility functions
│   │   ├── auth.py           # JWT and password hashing
│   │   └── email.py          # Email utilities
│   └── requirements.txt      # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── pages/            # React page components
│   │   │   ├── login.tsx
│   │   │   ├── dashboard.tsx
│   │   │   ├── keywords.tsx
│   │   │   └── ...
│   │   ├── components/       # Reusable components
│   │   │   ├── navbar.tsx
│   │   │   ├── LanguageSelector.tsx
│   │   │   └── ...
│   │   ├── contexts/        # React Context providers
│   │   │   └── LanguageContext.tsx
│   │   ├── api/             # API client functions
│   │   │   ├── axios.ts
│   │   │   ├── auth.ts
│   │   │   └── ...
│   │   └── types/           # TypeScript type definitions
│   ├── public/              # Static assets
│   └── package.json         # Node.js dependencies
│
├── .gitignore               # Git ignore rules
├── LICENSE                  # MIT License
└── README.md               # This file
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

**Windows Compatibility**: The scraper uses a thread-based approach for Windows compatibility, ensuring it works across all platforms.

### 4. Internationalization

Full i18n support with:

- Portuguese (default)
- English
- German
- Easy to add more languages via `LanguageContext.tsx`
- Language preference persisted in localStorage

### 5. User Actions

Users can interact with tenders through:

- **Favorites**: Mark important tenders
- **Archive**: Organize completed tenders
- **Ignore**: Hide irrelevant tenders
- **Notes**: Add custom notes and reminders

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: bcrypt with salt rounds
- **CORS Protection**: Configurable allowed origins
- **Environment Variables**: Sensitive data stored in `.env` files
- **Input Validation**: Pydantic schemas for request validation
- **SQL Injection Protection**: SQLAlchemy ORM with parameterized queries
- **Password Recovery**: Secure token-based password reset

## 🧪 Testing

### Backend

```bash
cd backend
pytest
```

### Frontend

```bash
cd frontend
npm test
```

## 📦 Production Deployment

### Backend

1. Set all required environment variables in `.env`
2. Use a production WSGI server (e.g., Gunicorn with Uvicorn workers)
3. Configure reverse proxy (Nginx) for SSL/TLS
4. Set up database backups
5. Configure logging and monitoring

### Frontend

1. Build the production bundle:

```bash
cd frontend
npm run build
```

2. Serve the `build` directory with a web server (Nginx, Apache, etc.)
3. Configure environment variables for production API URL

## 🤝 Contributing

This is a portfolio project. For questions or suggestions, please open an issue.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🛠️ Technologies Used

### Backend

- FastAPI
- SQLAlchemy
- Pydantic
- Playwright
- bcrypt
- python-jose
- MySQL

### Frontend

- React 18
- TypeScript
- Tailwind CSS
- React Router
- Axios
- React Icons

## 📝 Notes

- The scraper requires Playwright browsers to be installed: `playwright install chromium`
- For Windows users, the scraper automatically uses a thread-based approach for compatibility
- All sensitive configuration should be stored in `.env` files (never committed to version control)
- The project uses MySQL but can be adapted for PostgreSQL or other databases

## 🎓 Learning Outcomes

This project demonstrates:

- Full-stack development with modern frameworks
- RESTful API design and implementation
- Database design and ORM usage
- Authentication and authorization
- Web scraping and data processing
- AI/ML integration for business logic
- Internationalization (i18n)
- Responsive UI/UX design
- Security best practices
- Production deployment considerations

## 📄 License & Copyright

**Copyright © 2025 - All Rights Reserved**

This project is a **PORTFOLIO PROJECT** created for demonstration purposes only.

While this repository is publicly available for viewing as part of a professional portfolio,
**the use, reproduction, distribution, modification, or commercial exploitation of this
code is STRICTLY PROHIBITED without explicit written permission from the copyright holder.**

This project is NOT open source in the traditional sense. It is shared publicly
solely for the purpose of showcasing technical skills and project capabilities
to potential employers and clients.

**Unauthorized use of this code may result in legal action.**

For licensing inquiries or permission requests, please contact the repository owner.

See [LICENSE](LICENSE) file for full terms and conditions.

---

**Built with ❤️ for portfolio showcase**
