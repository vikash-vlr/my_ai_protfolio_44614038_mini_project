# AI-Powered Release Notes Generator from Git Commits

**Project:** AI-43 – Release Notes Generator from Commits

An AI-powered application that converts Git commit history into clear, user-friendly release notes and detailed technical changelogs.

## 1. Project Overview

Software development teams often struggle to convert technical Git commit messages into understandable release documentation.

This project automates that process using Python, Pandas, Streamlit, and the Groq AI API.

The application classifies commits, generates user release notes, and produces technical changelogs grouped by category.

## 2. Key Features

- **CSV Upload:** Upload Git commit history through a CSV file.
- **Data Validation:** Detects missing columns, empty files, invalid dates, and duplicate commits.
- **AI Commit Classification:** Classifies commits into Feature, Fix, Improvement, Docs, and Chore.
- **User Release Notes:** Generates simple, understandable release notes.
- **Technical Changelog:** Generates detailed technical changes grouped by category.
- **Category Breakdown:** Displays a visual breakdown of commit categories.
- **Separate Output Tabs:** Displays user release notes and technical changelogs separately.
- **Markdown Downloads:** Download both outputs as Markdown files.
- **Error Handling:** Handles invalid input and AI response errors.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| Pandas | CSV processing and data analysis |
| Groq API | AI-powered commit classification and documentation |
| JSON | Structured AI responses |
| Markdown | Release documentation |

## 4. Project Structure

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
│   └── commits.csv
│
├── prompts/
│   ├── classify.txt
│   ├── user_notes.txt
│   └── tech_changelog.txt
│
└── test_hash_validation.py
```

## 5. Installation and Setup

### Prerequisites

- Python 3.10 or higher
- Git
- Groq API key

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd release-notes-generator
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure the API key

Create a `.env` file in the project directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key
```

Never upload your actual `.env` file or API key to GitHub.

### Step 4: Run the application

```bash
python -m streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal.

## 6. CSV Input Format

The application expects the following CSV columns:

| Column | Description |
|---|---|
| commit_hash | Unique Git commit identifier |
| author | Commit author |
| date | Commit date |
| message | Git commit message |
| files_changed | Files modified |
| release_tag | Release version |

Sample release tag: `v1.3.0`

## 7. AI Workflow and Prompts

The application uses three prompt files:

- `prompts/classify.txt` – Classifies commits into predefined categories.
- `prompts/user_notes.txt` – Generates user-friendly release notes.
- `prompts/tech_changelog.txt` – Generates technical changelogs.

Python validates AI-generated commit references against the original selected release commits.

## 8. Testing and Validation

Testing covers:

- CSV validation and cleaning.
- Missing and invalid AI response fields.
- Invalid category types.
- Missing technical changelog entries.
- Duplicate commit hashes.
- Empty commit hashes.
- Missing descriptions and categories.
- Markdown download functionality.
- Error handling.

Refer to the project's test scripts and test results for detailed verification.

## 9. Responsible AI

- Uses commit data as the source of truth.
- Validates generated commit references.
- Avoids unsupported feature claims.
- Generates user-friendly descriptions.
- Keeps API credentials outside source code.
- Avoids uploading confidential or personal information.

## 10. Deployment

The application can be deployed using Streamlit Community Cloud.

**Live Application:** Add your deployed application URL here.

**GitHub Repository:** Add your repository URL here.

## 11. Future Improvements

- Additional automated test coverage.
- Improved AI response validation.
- Support for additional release formats.
- Enhanced user interface.
- Automated release documentation workflows.

## 12. Project Status

Core application development and Markdown download verification have been completed. Final testing, documentation, GitHub publishing, and deployment are in progress.