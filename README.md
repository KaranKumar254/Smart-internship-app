# Smart Internship & Career Recommendation System (Flask + MongoDB)

A clean, modern **light-theme** full‑stack web application for internship discovery and skill-based recommendations.

## Features
- User Authentication (Register/Login/Logout)
- Profile management: name + skills input
- Resume upload (PDF only)
- Internship recommendations based on skill match (MongoDB `$in` + overlap ranking)
- Dashboard: recommended + applied internships
- Internship search & filters (skills, location, company)
- Admin panel: add/edit/delete internships, view users and applications, update application status
- Loading animations + Toast notifications
- Responsive UI with Sidebar navigation and card-based design

## Tech Stack
- Backend: Python, Flask
- Database: MongoDB
- UI: Flask templates + CSS (light theme), FontAwesome icons

## Project Structure
```
frontend/   (placeholder — UI is served by Flask templates)
backend/
  app.py
  routes_*.py
  db.py
  utils.py
  seed.py
  requirements.txt
  .env.example
static/
  css/styles.css
  js/app.js
  uploads/resumes/
templates/
  base.html
  home.html
  dashboard.html
  internships.html
  applications.html
  profile.html
  auth/
  admin/
database/  (notes)
```

## Setup (Local)

### 1) Start MongoDB
Ensure MongoDB is running locally:
- `mongodb://localhost:27017`

### 2) Create virtualenv & install deps
```bash
cd smart-internship-app
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### 3) Configure environment
Copy the example env:
```bash
cp backend/.env.example backend/.env
```
Update `SECRET_KEY` if needed.

### 4) Seed dummy data
```bash
cd backend
python seed.py
```
Creates:
- Admin: `admin@demo.com` / `admin123`
- Sample internships

### 5) Run the app
```bash
python -m backend.run
```
Open: http://localhost:5000

## Notes
- Resume files are saved to `static/uploads/resumes/`
- Passwords are hashed using Werkzeug
- Recommendation logic is in `backend/routes_main.py` (`recommend_internships()`)

## Screens / Demo
- Home: landing + CTA
- Dashboard: recommended + recent applications
- Admin: internship CRUD + application status updates
