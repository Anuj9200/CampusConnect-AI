# CampusConnect-AI 🎓
### College Management & AI-Powered Student Support Platform

CampusConnect-AI is a web-based college support and management platform designed to simplify communication between students, faculty, and college administration.

The platform provides a centralized environment for student information, academic assistance, FAQ-based chatbot interactions, and support ticket management. It aims to make academic information more accessible while streamlining communication and query resolution.

---

## 📌 Project Overview

Students often face difficulties accessing academic information and getting timely responses to their queries. CampusConnect-AI aims to address these challenges through a centralized platform that combines college-related information, automated chatbot assistance, and structured support management.

The project follows a role-based architecture with dedicated modules for students, faculty, and administrators.

## ✨ Key Features

### 1. Student Module

**Implemented**
- Student authentication and session management.
- Student dashboard.
- Student profile access.
- Interactive college support chatbot.
- Access to academic information through chatbot interactions.
- View submitted support tickets.
- Track ticket status and responses.

**Planned Enhancements**
- Centralized academic document library.
- Student notifications and announcements.
- Improved academic information access.

### 2. Faculty Module

**Planned**
- Faculty authentication and dashboard.
- Faculty profile management.
- Subject assignments.
- Student query handling.
- Faculty-based support ticket assignment.

### 3. Admin Module

**Implemented**
- Admin authentication.
- Admin dashboard.
- View student support tickets.
- Review student queries and conversation history.
- Reply to student support requests.
- Resolve support tickets.
- Add FAQs to the database.

**Planned Enhancements**
- Complete FAQ management (view, edit and delete).
- Student account management.
- Faculty management.
- Academic document management.
- Announcements and notification management.

### 4. Chatbot & Academic Assistance

**Implemented**
- Rule-based chatbot using keyword matching.
- Department-specific and general FAQ retrieval.
- Responses to common college-related queries.
- Access to available academic information such as syllabus, timetable and subject details.
- Automatic escalation of unanswered queries through support tickets.
- Conversation history storage.

**Planned Enhancements**
- Large Language Model (LLM) integration.
- Retrieval-Augmented Generation (RAG).
- Context-aware answers from academic documents.
- Vector-based semantic search using ChromaDB.

### 5. Support Ticket Management

**Implemented**
- Automatic ticket creation for unanswered chatbot queries.
- Ticket status and priority management.
- Admin-side ticket review.
- Admin responses to student queries.
- Ticket resolution functionality.
- Student-side ticket tracking.

**Planned Enhancements**
- Complete two-way student-admin communication.
- Faculty-based ticket assignment.
- Improved ticket lifecycle and notification workflows.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| Database Connectivity | PyMySQL |
| Frontend | HTML5, CSS3, JavaScript |
| UI Framework | Bootstrap |
| Authentication | Session-Based Authentication |
| Environment Management | Python Virtual Environment, python-dotenv |
| Development Tools | VS Code, Git, GitHub, XAMPP |

---

## 🏗️ System Architecture

CampusConnect-AI follows a role-based architecture with three primary user groups.

```text
                  CampusConnect-AI
                         |
                Flask Web Application
                         |
          +--------------+--------------+
          |              |              |
       Student         Faculty         Admin
       Module          Module          Module
          |              |              |
          +--------------+--------------+
                         |
                 Application Logic
                         |
          +--------------+--------------+
          |              |              |
       Chatbot       Support Tickets    FAQs
          |              |              |
          +--------------+--------------+
                         |
                    MySQL Database
```

*Note: Faculty functionality and some planned modules are not yet fully implemented.*

---

## 🗄️ Database Design

The application uses MySQL for persistent data storage and Flask-SQLAlchemy for database interaction.

The database includes tables for:

| Table / Entity | Purpose |
|---|---|
| Users | User accounts and role information |
| Departments | Department information |
| Semesters | Academic semester records |
| Subjects | Subject information |
| Student Profiles | Student academic details |
| Faculty Profiles | Faculty information |
| Faculty Subjects | Faculty-subject assignments |
| Documents | Academic document records |
| FAQs | Frequently asked questions and answers |
| Conversations | Student chatbot conversations |
| Chat Messages | Stored conversation messages |
| Tickets | Student support requests |
| Ticket Responses | Responses to support tickets |
| Notifications | Notification records |
| Feedback | Student feedback records |

---

## 📂 Project Structure

```text
CampusConnect-AI/
│
├── app.py
├── models.py
├── extensions.py
├── init_db.py
├── requirements.txt
├── .env
│
├── templates/
│   ├── student/
│   ├── admin/
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```

*The structure is illustrative. Update it to reflect the actual folders and files in the repository.*

---

## ⚙️ Installation & Setup

### Prerequisites

Make sure you have installed:

- Python 3.x
- MySQL Server
- Git
- A code editor such as VS Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/CampusConnect-AI.git
cd CampusConnect-AI
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root and configure your database credentials using the variable names expected by `app.py`.

Example:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=campusconnect_ai
```

Never upload your actual credentials or secret keys to GitHub.

### Step 5: Configure MySQL Database

1. Start your MySQL server.
2. Create the `campusconnect_ai` database.
3. Import or configure the required database schema and initial records.
4. Ensure the database tables match the application models.

**Important:** The application expects the existing database schema. Do not run database initialization or table-creation commands blindly against an existing database.

### Step 6: Run the Application

```bash
python app.py
```

Open your browser and navigate to:

```text
http://127.0.0.1:5000/
```

---

## 🔐 Security Considerations

The application includes:
- Password hashing for user authentication.
- Session-based authentication.
- Role-based access control.
- Environment-based database configuration.

Further security improvements, including CSRF protection, secure session configuration, and comprehensive input validation, are part of the ongoing development process.

---

## 🚀 Future Enhancements

The long-term vision of CampusConnect-AI includes:

- **Generative AI Integration:** Integrating LLMs for more intelligent academic assistance.
- **RAG-Based Chatbot:** Retrieving relevant information from uploaded academic documents.
- **Vector Database:** Using ChromaDB for semantic search and document retrieval.
- **Academic Document Management:** Centralized upload and access to academic resources.
- **Faculty Portal:** Dedicated faculty dashboard and subject-wise query management.
- **Notification System:** Announcements and real-time student notifications.
- **Analytics Dashboard:** Insights into student queries and support activity.
- **Feedback System:** Collecting feedback to improve the platform.

---

## 🎯 Project Goals

- Centralize college-related academic information.
- Improve communication between students and college administration.
- Reduce repetitive manual query handling.
- Provide structured student support through ticket management.
- Build a foundation for AI-powered academic assistance.

---

## 👨‍💻 Author

**Anuj Tiwari**

BCA Student | Graphic Era Hill University

- LinkedIn: [Anuj Tiwari](https://www.linkedin.com/in/anuj-tiwari-907b0a405/)
- GitHub: [Anuj Tiwari](https://github.com/)

---

## 📌 Project Status

**Currently under active development.**

CampusConnect-AI is being developed incrementally, with existing student support and chatbot functionality being expanded into a comprehensive college management and academic assistance platform.

