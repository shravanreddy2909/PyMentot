# PyMentor 🎓

### Your Personal AI-Powered Python Learning Companion

PyMentor is an AI-powered Python learning platform designed to help beginners learn Python through interactive quizzes, personalized progress tracking, and an AI tutor.

The goal is to make learning Python more structured, practical, and engaging.

## ✨ Features

- **AI Python Tutor:** Get beginner-friendly explanations and step-by-step Python guidance powered by Google Gemini.
- **Interactive Quizzes:** Test your knowledge with randomized Python questions.
- **User Authentication:** Register and log in using your username or email.
- **Personalized Dashboard:** View your individual learning progress and quiz history.
- **Topic-wise Analytics:** Understand your performance across different Python topics.
- **Learning Recommendations:** Identify topics that need more practice.
- **Cloud Database:** Supabase stores account information and quiz activity.
- **Clean User Interface:** A simple, responsive Streamlit experience.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Streamlit | User interface |
| Supabase | Cloud database |
| Google Gemini API | AI-powered tutoring |
| Pandas | Data processing |
| Scikit-learn | Machine learning prototype |

## 📚 Python Topics

The quiz question bank covers:

- Variables
- Data Types
- Operators
- Conditions
- Loops
- Lists
- Strings
- Dictionaries
- Functions
- Object-Oriented Programming

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/shravanreddy2909/PyMentot.git
cd PyMentot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_secret_key
```

Never commit your real API keys or secret credentials.

### 4. Configure Supabase

Create a Supabase project and configure the required database tables using the SQL schema provided for this project.

### 5. Run PyMentor

```bash
streamlit run app.py
```

The application will open in your browser.

## ☁️ Deployment

PyMentor can be deployed using Streamlit Community Cloud.

1. Push the project to GitHub.
2. Connect your GitHub account to Streamlit Community Cloud.
3. Select this repository and the `main` branch.
4. Set `app.py` as the main application file.
5. Add the required environment secrets in Streamlit Cloud.
6. Deploy the application.

Required secrets:

```toml
GEMINI_API_KEY = "your_gemini_api_key"
SUPABASE_URL = "your_supabase_project_url"
SUPABASE_KEY = "your_supabase_secret_key"
```

## 🔐 Security

- Passwords are stored as PBKDF2-HMAC-SHA256 hashes with individual salts.
- API credentials are stored outside the source code.
- Student quiz history is queried using the authenticated student ID.

## 🎯 Project Goal

To build a practical AI-assisted learning environment that helps students understand Python concepts, practice regularly, and monitor their progress.

## 👨‍💻 Author

**Shravan Reddy**

GitHub: [@shravanreddy2909](https://github.com/shravanreddy2909)

---

*Built with Python, AI, and a passion for learning.*
