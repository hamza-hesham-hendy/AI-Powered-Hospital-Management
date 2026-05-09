# AI-Powered Hospital Management System

This project is a comprehensive hospital management system built with Django, featuring an integrated AI-powered triage pipeline and chatbot assistance. It streamlines hospital operations, handles appointment scheduling, and utilizes advanced AI capabilities (powered by Gemini) to assist with diagnostics and patient queries.

## 🚀 Features

- **AI Triage Pipeline**: Evaluates patient symptoms using Gemini AI to provide initial diagnostic predictions and severity assessments.
- **Smart Appointment Scheduling**: Integrates triage results directly into the appointment booking flow.
- **Interactive AI Chatbot**: A public-facing assistant that handles queries using dynamic, context-aware responses (Retrieval-Augmented Generation / RAG).
- **Patient & Doctor Management**: Complete CRUD operations for hospital staff and patient records.
- **Modern User Interface**: A professional, cohesive, and responsive design system ensuring an excellent user experience.
- **Authentication**: Secure login, logout, and registration for users.

## 🛠️ Technology Stack

- **Backend**: Python, Django
- **Database**: SQLite
- **AI Integration**: Google Gemini API
- **Frontend**: HTML5, Vanilla CSS (Modern Design Aesthetics), JavaScript

## ⚙️ Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/hamza-hesham-hendy/AI-Powered-Hospital-Management.git
   cd AI-Powered-Hospital-Management
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Ensure you have your dependencies listed or use `uv` if applicable)*

4. **Environment Variables:**
   Create a `.env` file in the root directory and add your API keys:
   ```env
   GEMINI_API_KEY=your_api_key_here
   SECRET_KEY=your_django_secret_key
   ```

5. **Run Migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the Development Server:**
   ```bash
   python manage.py runserver
   ```

## 🔒 Environment Notes

Sensitive files such as `.env`, `db.sqlite3`, and generated PDF reports are specifically excluded from this repository via `.gitignore` to maintain security and keep the repository clean.
