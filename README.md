# Customer Support Ticket System

A college mini-project web application built with **Python Flask, SQLite, HTML, CSS, Bootstrap and JavaScript**.

## Features

- Customer registration, login and logout (passwords are hashed)
- Role-based dashboards for customers, support agents and administrators
- Create tickets with category and priority
- View ticket details and conversation history; customers and agents can reply
- Admin can assign tickets to agents, update status, manage user roles and delete tickets
- Agents can view assigned tickets and update their status
- Search tickets by ticket ID or text and filter by status, priority and category
- Customer feedback after ticket resolution
- Admin reports for ticket status, priority and feedback
- SQLite database and demo users are initialized automatically

## Run locally (Windows / macOS / Linux)

Python 3.9+ is required.

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bat
venv\\Scripts\\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

Install packages and start:

```bash
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in a browser.

## Demo login accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@example.com | admin123 |
| Support Agent | agent@example.com | agent123 |
| Customer | Register a new account | Choose during registration |

For a classroom demo, log in as admin, assign a ticket to the demo agent, then log in as that agent in a separate browser/incognito session.

## GitHub upload

1. Download and extract this project ZIP.
2. Open GitHub in your browser and sign in.
3. Tap **+** → **New repository**.
4. Enter `customer-support-ticket-system`, choose **Public** or **Private**, then create it.
5. In the repository choose **Add file** → **Upload files**.
6. Upload the files and folders *inside* the `Customer_Support_Ticket_System` folder (not the outer folder), then commit.

## Deployment note

This repository includes a `Procfile` for a Python host that supports Gunicorn. Set the environment variable `SECRET_KEY` to a long random value on the host. The included SQLite database is suitable for local/college demonstration. Many free hosting services use temporary storage, so SQLite data may reset after redeployment/restart; use a persistent disk or a managed database for a continuously hosted demo. GitHub stores the source code; **GitHub Pages cannot run this Flask/Python backend**.

## Project documentation

See [`PROJECT_REPORT.md`](PROJECT_REPORT.md) for the abstract, objectives, existing and proposed systems, requirements, database design, ER diagram, DFD, test cases, future enhancements and conclusion.

## Limitations

This is an educational mini-project, not a production-ready helpdesk. Before real-world use, add CSRF protection, stronger account administration, rate limiting, audit logging, secure password reset, and a persistent production database. Change the demo passwords and set a secure `SECRET_KEY` before deployment.
