# Test Log - Release Notes Generator (AI-43)

## 1. Initial Test Runs (Before Prompt Change)

| Test ID | Scenario | Input / Steps | Expected Result | Status (Pass/Fail) | Actual Result / Notes |
|---|---|---|---|---|---|
| TC-01 | Default dataset load | Open app with `data/commits.csv` (80+ rows) | Loads CSV, validates required columns, shows cleaning metrics | | |
| TC-02 | Missing required column | Upload CSV missing `release_tag` or `commit_hash` | Displays clear error message and stops cleanly | | |
| TC-03 | Empty CSV file | Upload an empty `.csv` file | Displays clear error message without crashing | | |
| TC-04 | Merge commit removal | Select a release containing merge commits | Merge commits removed by pandas and count shown | | |
| TC-05 | Groq connection check | Click **Test Groq API Connection** in sidebar | Confirms connection using configured Groq model | | |
| TC-06 | Standard release notes | Select a normal release tag and click **Generate Release Notes** | Category chart renders; User & Technical tabs show valid hashes | | |
| TC-07 | Vague commit message (`"fix"`) | Test a release/commit with vague `"fix"` or `"fix typo"` | Classified into a valid category and mapped to its real hash | | |
| TC-08 | Chore-only release | Select a release containing only `Chore` commits | Chart shows `Chore`; User Notes shows no features/fixes; no error | | |
| TC-09 | Commit hash validation | Check hashes shown in User & Technical notes | Every hash exists in the selected release's CSV rows | | |
| TC-10 | Dual Markdown downloads | Click download buttons for both User and Technical notes | Two separate `.md` files download cleanly | | |
| TC-11 | User notes tone & safety | Read User Release Notes output carefully | Plain language, no jargon/ticket IDs/secrets, no unbuilt features | | |

---

## 2. Single Prompt Change

* **Target prompt file:** `prompts/tech_changelog.txt`
* **Change made:** Instructed the model to omit categories with zero commits and not write placeholder lines like `"No changes"` or `"No documentation changes"`.

---

## 3. Re-Test After Prompt Change

| Test ID | Re-Tested Scenario | Status (Pass/Fail) | What Changed / Honest Assessment |
|---|---|---|---|
| TC-06 (Re-test) | Standard release technical changelog | | |
| TC-08 (Re-test) | Chore-only release technical changelog | | |

* **Did the single prompt change help?** *(Write an honest summary of whether warnings/filler items decreased and output quality improved or stayed mixed.)*
