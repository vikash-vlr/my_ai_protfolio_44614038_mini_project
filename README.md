# 📝 AI-Powered Release Notes Generator

An AI-powered Python application that transforms Git commit history into clear, user-friendly release notes and detailed technical changelogs using **Groq AI, Streamlit, and Pandas**.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)](https://streamlit.io/)
[![AI](https://img.shields.io/badge/AI-Groq-orange)](https://groq.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📌 Project Overview

Writing release documentation manually from Git commit history can be time-consuming and difficult.

This project automates release documentation by analyzing Git commits and using AI to generate:

- **User Release Notes:** Simple, understandable descriptions of new features and bug fixes.
- **Technical Changelog:** Detailed technical changes organized by commit category.

The application provides a Streamlit dashboard for uploading commit data, selecting release versions, validating records, generating documentation, and downloading results.

## ✨ Key Features

### 1. CSV Upload and Validation
- Upload Git commit history using CSV files.
- Validate required CSV columns.
- Detect empty CSV files and missing columns.
- Identify and remove duplicate commits.
- Detect invalid dates and clean commit records.
- Remove merge commits and incomplete records.

### 2. AI-Powered Commit Classification

Automatically classifies Git commits into five categories:

| Category | Description |
|---|---|
| Feature | New functionality |
| Fix | Bug fixes |
| Improvement | Existing functionality improvements |
| Docs | Documentation changes |
| Chore | Maintenance and other changes |

### 3. User Release Notes
- Generates simple, user-friendly release descriptions.
- Organizes new features and bug fixes.
- Avoids unnecessary technical terminology.
- Includes validated commit references.

### 4. Technical Changelog
- Generates detailed technical documentation.
- Groups changes by category.
- Includes validated commit references.
- Helps developers understand release changes.

### 5. Dashboard and Visualization
- Release version selection.
- Commit history display.
- Contributor statistics.
- Files changed metrics.
- Category breakdown visualization.
- Separate output tabs for documentation.

### 6. Markdown Downloads

Download generated documentation independently:

- User Release Notes (`.md`)
- Technical Changelog (`.md`)

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive web interface |
| Pandas | CSV processing and data validation |
| Groq API | AI-powered documentation generation |
| JSON | Structured AI responses |
| Plotly | Data visualization |
| Markdown | Downloadable release documentation |
| Git | Version control |

## 📂 Project Structure

```text
release-notes-generator/
│
├── app.py
├── groq_client.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── data/
│   ├── commits.csv
│   ├── duplicate_test.csv
│   ├── empty_test.csv
│   ├── invalid_date_test.csv
│   ├── invalid_test.csv
│   ├── merge_test.csv
│   ├── missing_columns_test.csv
│   └── no_commits_test.csv
│
├── prompts/
│   ├── classify.txt
│   ├── user_notes.txt
│   └── tech_changelog.txt
│
├── check_markdown_encoding.py
├── test_hash_validation.py
└── test_technical_changelog.py
```

## 🚀 Installation and Setup

### Prerequisites

- Python 3.10 or higher
- Git
- Groq API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/vikash-vlr/release-notes-generator.git

cd release-notes-generator
```

### Step 2: Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure Groq API

Create a `.env` file in the project root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from:

https://console.groq.com/keys

**Security:** Never upload your actual `.env` file or API key to GitHub.

The application also supports Streamlit Secrets for secure API key configuration.

### Step 5: Run the Application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## 📊 CSV Input Format

The application requires the following CSV columns:

| Column | Description |
|---|---|
| `commit_hash` | Unique Git commit identifier |
| `author` | Commit author |
| `date` | Commit date |
| `message` | Git commit message |
| `files_changed` | Number of files changed |
| `release_tag` | Release version identifier |

Example:

```csv
commit_hash,author,date,message,files_changed,release_tag
abc123,Vikash,2026-12-01,Add login feature,3,v1.3.0
def456,Developer,2026-12-02,Fix login validation,2,v1.3.0
ghi789,Developer,2026-12-03,Update documentation,1,v1.3.0
```

A sample dataset is available in `data/commits.csv`.

## 🤖 AI Workflow

The application follows this workflow:

1. Upload or load Git commit data.
2. Validate and clean CSV records.
3. Select a release version.
4. Send commit information to Groq AI for classification.
5. Generate user-friendly release notes.
6. Generate a technical changelog.
7. Validate AI-generated commit references.
8. Display generated documentation.
9. Download both Markdown files.

### Prompt Files

The application uses three prompt templates:

| File | Purpose |
|---|---|
| `prompts/classify.txt` | Commit classification |
| `prompts/user_notes.txt` | User release notes |
| `prompts/tech_changelog.txt` | Technical changelog |

### AI Validation

The application includes safeguards to:

- Validate AI-generated JSON responses.
- Reject invalid commit categories.
- Verify commit hashes against original release data.
- Reject unknown or duplicate commit references.
- Check that all commits receive classifications.

## 🧪 Testing

The project includes test scripts and sample CSV files for validation.

Run the available Python test scripts:

```powershell
python test_hash_validation.py

python test_technical_changelog.py

python check_markdown_encoding.py
```

CSV test datasets include:

- Empty CSV files.
- Duplicate commit records.
- Invalid dates.
- Missing required columns.
- Invalid CSV data.
- Merge commits.
- CSV files without commit records.

## 🔐 Security and Error Handling

- API credentials are stored outside application source code.
- `.env` is excluded using `.gitignore`.
- Invalid CSV data is handled with validation checks.
- Groq authentication and rate-limit errors are handled.
- AI-generated commit references are validated against source data.

Avoid uploading confidential or sensitive commit information to external AI services.

## 📸 Application Screenshots

Screenshots of the Streamlit application can be added here.

Suggested screenshots:

1. Application dashboard.
2. CSV validation report.
3. Commit classification and category breakdown.
4. User Release Notes.
5. Technical Changelog.
6. Markdown download buttons.

## 📌 Project Status

**Core application development and GitHub publishing completed.**

The application includes CSV validation, AI-powered commit classification, release documentation generation, and Markdown downloads.

## 🔗 Project Links

- **GitHub Repository:** https://github.com/vikash-vlr/release-notes-generator
- **Groq Console:** https://console.groq.com/
- **Streamlit Documentation:** https://docs.streamlit.io/

---

## 👨‍💻 Author

**Vikash R**

GitHub: https://github.com/vikash-vlr

---

⭐ If you find this project useful, consider giving the repository a star!