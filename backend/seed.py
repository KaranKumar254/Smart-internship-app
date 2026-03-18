"""Seed dummy internships and a demo admin user.

Run:
  python seed.py

It uses MONGO_URI and MONGO_DB from environment (or defaults).
"""

import os
from datetime import datetime
from pymongo import MongoClient
from werkzeug.security import generate_password_hash

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "smart_internship_db")


def main():
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB]

    users = db["users"]
    internships = db["internships"]

    users.create_index("email", unique=True)

    # Create demo admin
    admin_email = "admin@demo.com"
    if not users.find_one({"email": admin_email}):
        users.insert_one(
            {
                "name": "Demo Admin",
                "email": admin_email,
                "password": generate_password_hash("admin123"),
                "skills": ["Python", "Flask", "MongoDB"],
                "resume": None,
                "role": "admin",
                "created_at": datetime.utcnow(),
            }
        )
        print("Created admin: admin@demo.com / admin123")

    if internships.count_documents({}) == 0:
        sample = [
            {
                "title": "Software Engineering Intern",
                "company": "BlueSky Labs",
                "skills_required": ["Python", "Flask", "Git", "REST APIs"],
                "location": "Bengaluru",
                "stipend": "₹25,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Work on backend services, APIs, and product features in a fast-paced team.",
            },
            {
                "title": "Frontend Intern (React)",
                "company": "Nimbus Tech",
                "skills_required": ["JavaScript", "React", "HTML", "CSS"],
                "location": "Remote",
                "stipend": "₹20,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Build responsive UI components and collaborate with designers for a SaaS dashboard.",
            },
            {
                "title": "Data Analyst Intern",
                "company": "InsightWorks",
                "skills_required": ["SQL", "Excel", "Python", "Pandas"],
                "location": "Hyderabad",
                "stipend": "₹18,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Analyze datasets, create dashboards, and generate insights for business stakeholders.",
            },
            {
                "title": "ML Intern (NLP)",
                "company": "Aurora AI",
                "skills_required": ["Python", "Machine Learning", "NLP", "PyTorch"],
                "location": "Pune",
                "stipend": "₹30,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Experiment with NLP models, build prototypes, and evaluate on real-world datasets.",
            },
            {
                "title": "DevOps Intern",
                "company": "CloudHarbor",
                "skills_required": ["Linux", "Docker", "CI/CD", "AWS"],
                "location": "Chennai",
                "stipend": "₹22,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Help automate deployments, improve reliability, and maintain CI pipelines.",
            },
            {
                "title": "Cybersecurity Intern",
                "company": "SecureWave",
                "skills_required": ["Networking", "Linux", "OWASP", "Burp Suite"],
                "location": "Mumbai",
                "stipend": "₹24,000/month",
                "posted_date": datetime.utcnow(),
                "description": "Assist with security testing, vulnerability assessment, and reporting.",
            },
        ]
        internships.insert_many(sample)
        print("Inserted sample internships.")

    print("Done.")


if __name__ == "__main__":
    main()
