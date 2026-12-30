# CampusConnect-AI 🎓

**A Flask-based College Support and Query Management System**

CampusConnect-AI is a web-based college support platform designed to help students access academic information and raise queries through an interactive chatbot. It also provides an admin interface to manage student queries and support requests.

## 🚀 Features

### 👨‍🎓 Student Module
- Secure student login and session-based authentication.
- Student dashboard and profile access.
- Interactive chatbot for college-related queries.
- Department-specific and general FAQ-based responses.
- Access to academic information such as syllabus, timetable and subject details.
- Submit support requests when the chatbot cannot answer a query.
- View submitted support tickets and their status.

### 🛠️ Admin Module
- Admin authentication and dashboard.
- View and manage student support tickets.
- Review student queries and conversation history.
- Respond to student support requests.
- Resolve support tickets.
- Add FAQs to improve chatbot responses.

### 🤖 Chatbot Functionality
- Rule-based chatbot using keyword matching.
- Department-specific and general FAQ retrieval.
- Handles common student queries.
- Automatically escalates unanswered queries by creating support tickets.

## 🧰 Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| Authentication | Session-Based Authentication |
| Database Connectivity | PyMySQL |
| Environment Management | Python Virtual Environment, python-dotenv |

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
│   ├── admin/
│   ├── student/
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```

*Note: The structure above is representative. Adjust folder names to match the actual repository.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/CampusConnect-AI.git
cd CampusConnect-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory:

```env
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=campusconnect_ai
```

Add any other environment variables required by your application. Never commit your actual database credentials or secret keys.

### 5. Configure the Database

- Install and start MySQL.
- Create the database `campusconnect_ai`.
- Import or configure the existing database tables and required initial data.
- Ensure the database schema matches the SQLAlchemy models.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🔐 Security Considerations

- Password hashing for user authentication.
- Session-based access control.
- Role-based access for student and admin modules.
- Environment variables for database configuration.

## 🎯 Project Objective

The objective of CampusConnect-AI is to simplify communication between students and college administration by providing a centralized platform for academic information, automated FAQ-based assistance and structured query management.

## 🔮 Future Enhancements

- Integration of Large Language Models (LLMs).
- Retrieval-Augmented Generation (RAG) for document-based academic assistance.
- Faculty module and subject-wise query assignment.
- Academic document management.
- Student notifications and announcements.
- Analytics dashboard and student feedback system.

## 👨‍💻 Author

**Anuj Tiwari**

BCA Student | Graphic Era Hill University

- [LinkedIn](https://www.linkedin.com/in/anuj-tiwari-907b0a405/)
- [GitHub](https://github.com/)
