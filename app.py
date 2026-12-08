
import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from groq_client import (
    GROQ_MODEL,
    GroqConfigurationError,
    generate_with_groq,
)

VALID_CATEGORIES = ["Feature", "Fix", "Improvement", "Docs", "Chore"]
PROMPTS_DIR = Path("prompts")


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Release Notes Generator",
    page_icon="📝",
    layout="wide",
)


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown(
    """
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1e293b;
    }

    .description {
        font-size: 1.05rem;
        color: #64748b;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ==========================================
# 3. PROJECT TITLE
# ==========================================

st.markdown(
    '<div class="main-title">📝 Release Notes Generator</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="description">'
    "Generate user-friendly release notes and a technical changelog from Git commit history. "
    "Upload your commit CSV file and select a release version."
    "</div>",
    unsafe_allow_html=True,
)

st.divider()


# ==========================================
# 4. SIDEBAR SETTINGS & GROQ CONNECTION TEST
# ==========================================

st.sidebar.title("⚙️ Project Settings")
st.sidebar.subheader("Upload Commit Data")

st.sidebar.divider()
st.sidebar.subheader("🤖 Groq AI Connection")
st.sidebar.caption(f"Model: {GROQ_MODEL}")

if st.sidebar.button("Test Groq API Connection"):
    with st.spinner("Connecting to Groq..."):
        try:
            result = generate_with_groq(
                prompt="Reply with exactly: Groq connection successful.",
                system_prompt="You are a connection testing assistant.",
            )

            st.sidebar.success("Groq API connected successfully!")
            st.sidebar.write(result)

        except GroqConfigurationError as error:
            st.sidebar.error(str(error))

        except Exception as error:
            st.sidebar.error(str(error))


# ==========================================
# 5. CSV FILE UPLOAD & LOADING
# ==========================================

uploaded_file = st.sidebar.file_uploader(
    "Choose your CSV file",
    type=["csv"],
)

df: pd.DataFrame | None = None

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        st.sidebar.success("CSV uploaded successfully!")

    except pd.errors.EmptyDataError:
        st.error("Uploaded CSV file is empty.")
        st.stop()

    except Exception as error:
        st.error(f"Error reading CSV: {error}")
        st.stop()

else:
    default_file = Path("data/commits.csv")

    if default_file.exists():
        try:
            df = pd.read_csv(default_file)
            st.sidebar.info("Using default project dataset.")

        except pd.errors.EmptyDataError:
            st.error("Default CSV file is empty.")
            st.stop()

        except Exception as error:
            st.error(f"Error loading CSV: {error}")
            st.stop()

    else:
        st.info("Please upload your commits CSV file using the sidebar.")
        st.stop()


# ==========================================
# 6. VALIDATE & CLEAN CSV DATA
# ==========================================

required_columns = [
    "commit_hash",
    "author",
    "date",
    "message",
    "files_changed",
    "release_tag",
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(
        "Missing required CSV columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

if df.empty:
    st.error("The CSV file contains no commit records.")
    st.stop()

original_count = len(df)

text_columns = [
    "commit_hash",
    "author",
    "message",
    "release_tag",
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

df[text_columns] = df[text_columns].replace("", pd.NA)

essential_columns = [
    "commit_hash",
    "author",
    "message",
    "release_tag",
]

missing_removed = int(
    df[essential_columns].isna().any(axis=1).sum()
)

df = df.dropna(subset=essential_columns).copy()

# Remove duplicate commits
before_duplicates = len(df)

df = df.drop_duplicates(
    subset=["commit_hash"],
    keep="first",
).copy()

duplicates_removed = before_duplicates - len(df)

# Remove merge commits
merge_mask = df["message"].str.match(
    r"^\s*Merge(\s|:)",
    case=False,
    na=False,
)

merge_removed = int(merge_mask.sum())

df = df[~merge_mask].copy()

# Validate dates
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce",
)

invalid_dates = int(df["date"].isna().sum())

# Clean files_changed
df["files_changed"] = (
    pd.to_numeric(df["files_changed"], errors="coerce")
    .fillna(0)
    .clip(lower=0)
    .astype(int)
)

if df.empty:
    st.error("No valid commits remain after cleaning.")
    st.stop()


# ==========================================
# 7. CSV DATA CLEANING REPORT
# ==========================================

st.subheader("🧹 CSV Data Cleaning Report")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Original Commits", original_count)
col2.metric("Valid Commits", len(df))
col3.metric("Duplicates Removed", duplicates_removed)
col4.metric("Merge Commits Removed", merge_removed)

if missing_removed > 0:
    st.warning(
        f"{missing_removed} rows removed due to missing essential values."
    )

if invalid_dates > 0:
    st.warning(
        f"{invalid_dates} commits contain invalid dates."
    )

st.success("CSV validation and cleaning completed successfully!")

st.divider()


# ==========================================
# 8. RELEASE VERSION SELECTION & METRICS
# ==========================================

st.subheader("📦 Select Release Version")

release_versions = sorted(
    df["release_tag"].dropna().astype(str).unique().tolist()
)

if not release_versions:
    st.warning("No release versions found in the CSV.")
    st.stop()

selected_release = st.selectbox(
    "Choose a release version",
    release_versions,
)

filtered_df = (
    df[df["release_tag"].astype(str) == selected_release]
    .copy()
    .reset_index(drop=True)
)

avg_files = (
    round(float(filtered_df["files_changed"].mean()), 1)
    if len(filtered_df) > 0
    else 0.0
)

st.divider()

st.subheader("📊 Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Commits", len(filtered_df))

with col2:
    st.metric("Contributors", int(filtered_df["author"].nunique()))

with col3:
    st.metric(
        "Files Changed",
        int(filtered_df["files_changed"].sum()),
    )

with col4:
    st.metric("Avg Files / Commit", avg_files)


# ==========================================
# 9. FILTERED COMMIT HISTORY
# ==========================================

st.divider()

st.subheader("📋 Filtered Commit History")

st.write(
    f"Displaying **{len(filtered_df)}** non-merge commit records "
    f"for **{selected_release}**."
)

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True,
)


# ==========================================
# 10. GROQ AI HELPERS
# ==========================================

def read_prompt_file(filename: str, fallback: str) -> str:
    path = PROMPTS_DIR / filename

    if path.exists():
        content = path.read_text(encoding="utf-8").strip()

        if content:
            return content

    return fallback


# ==========================================
# 11. CORRECTED JSON RESPONSE PARSER
# ==========================================

def parse_json_response(raw_text: str) -> dict[str, Any]:
    if not isinstance(raw_text, str):
        raise ValueError("AI returned a non-text response.")

    cleaned = raw_text.strip()

    if not cleaned:
        raise ValueError("AI returned an empty response.")

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        cleaned = "\n".join(lines).strip()

    start_idx = cleaned.find("{")
    end_idx = cleaned.rfind("}")

    if start_idx != -1 and end_idx != -1 and end_idx >= start_idx:
        cleaned = cleaned[start_idx : end_idx + 1]

    parsed = json.loads(cleaned)

    if not isinstance(parsed, dict):
        raise ValueError("AI output JSON root must be an object.")

    return parsed


# ==========================================
# 12. COMMIT HASH VALIDATION
# ==========================================

def validate_commit_hashes(
    candidate: Any,
    valid_hashes: set[str],
) -> list[str]:

    if not isinstance(candidate, list):
        return []

    verified: list[str] = []

    for item in candidate:
        h = str(item).strip()

        if h in valid_hashes and h not in verified:
            verified.append(h)

    return verified


# ==========================================
# 13. AI COMMIT CLASSIFICATION
# ==========================================

def classify_release_commits(
    release_commits: pd.DataFrame,
) -> pd.DataFrame:

    if release_commits.empty:
        raise ValueError("No commits available for classification.")

    required = {
        "commit_hash",
        "message",
        "files_changed",
    }

    missing = required - set(release_commits.columns)

    if missing:
        raise ValueError(
            "Cannot classify commits because these columns are missing: "
            + ", ".join(sorted(missing))
        )

    payload = release_commits[
        ["commit_hash", "message", "files_changed"]
    ].to_dict(orient="records")

    fallback_prompt = (
        "You are an expert software release engineer.\n"
        "Classify every Git commit into exactly one category: "
        "Feature, Fix, Improvement, Docs, or Chore.\n"
        "Preserve each commit_hash exactly as supplied. Do not invent, "
        "skip, or duplicate hashes.\n"
        "Return ONLY valid JSON in this format:\n"
        '{"classifications": [{"commit_hash": "...", "category": "Feature"}]}\n'
        "Commits:\n{{COMMITS_JSON}}"
    )

    prompt = read_prompt_file(
        "classify.txt",
        fallback_prompt,
    ).replace(
        "{{COMMITS_JSON}}",
        json.dumps(payload, indent=2, default=str),
    )

    raw = generate_with_groq(
        prompt=prompt,
        system_prompt=(
            "You are an expert software release engineer. "
            "Return strict JSON only and never invent commit hashes."
        ),
    )

    data = parse_json_response(raw)

    items = data.get("classifications")

    if not isinstance(items, list) or not items:
        raise ValueError(
            "AI classification returned an empty or invalid "
            "'classifications' list."
        )

    valid_categories = {
        category.casefold(): category
        for category in VALID_CATEGORIES
    }

    valid_hashes = set(
        release_commits["commit_hash"].astype(str).str.strip()
    )

    category_map: dict[str, str] = {}

    for index, entry in enumerate(items, start=1):

        if not isinstance(entry, dict):
            raise ValueError(
                f"AI classification item {index} is not a JSON object."
            )

        commit_hash = str(
            entry.get("commit_hash", "")
        ).strip()

        category_text = str(
            entry.get("category", "")
        ).strip()

        if not commit_hash:
            raise ValueError(
                f"AI classification item {index} is missing its commit_hash."
            )

        if commit_hash not in valid_hashes:
            raise ValueError(
                f"AI returned an unknown commit hash: {commit_hash}"
            )

        if commit_hash in category_map:
            raise ValueError(
                f"AI returned a duplicate classification for commit: "
                f"{commit_hash}"
            )

        category = valid_categories.get(
            category_text.casefold()
        )

        if category is None:
            raise ValueError(
                f"AI returned invalid category '{category_text}' "
                f"for commit {commit_hash}."
            )

        category_map[commit_hash] = category

    missing_hashes = valid_hashes - set(category_map)

    if missing_hashes:
        missing_list = ", ".join(sorted(missing_hashes))

        raise ValueError(
            "AI did not classify every commit. Missing commit hashes: "
            + missing_list
        )

    classified = release_commits.copy()

    classified["commit_hash"] = (
        classified["commit_hash"].astype(str).str.strip()
    )

    classified["category"] = (
        classified["commit_hash"].map(category_map)
    )

    if classified["category"].isna().any():
        raise ValueError(
            "One or more commits do not have a validated category."
        )

    return classified


# ==========================================
# 14. GENERATE USER RELEASE NOTES
# ==========================================

def generate_user_notes_ai(
    release_tag: str,
    classified_df: pd.DataFrame,
) -> tuple[dict[str, list[dict[str, Any]]], list[str]]:

    eligible = classified_df[
        classified_df["category"].isin(["Feature", "Fix"])
    ]

    if eligible.empty:
        return {
            "features": [],
            "fixes": [],
        }, []

    valid_hashes = set(
        classified_df["commit_hash"].tolist()
    )

    payload = eligible[
        ["commit_hash", "category", "message"]
    ].to_dict(orient="records")

    fallback_prompt = (
        "Write clear end-user release notes for {{RELEASE_TAG}} "
        "using ONLY Feature and Fix commits.\n"
        "Use plain language with NO technical jargon, code terms, "
        "internal ticket IDs, secrets, or unbuilt features.\n"
        "Every item MUST include real commit_hashes from the provided commits.\n"
        "Return ONLY valid JSON:\n"
        '{"features": [{"title": "...", "summary": "...", '
        '"commit_hashes": ["..."]}], '
        '"fixes": [{"title": "...", "summary": "...", '
        '"commit_hashes": ["..."]}]}\n'
        "Commits:\n{{COMMITS_JSON}}"
    )

    prompt = (
        read_prompt_file(
            "user_notes.txt",
            fallback_prompt,
        )
        .replace("{{RELEASE_TAG}}", release_tag)
        .replace(
            "{{COMMITS_JSON}}",
            json.dumps(payload, indent=2),
        )
    )

    raw = generate_with_groq(
        prompt=prompt,
        system_prompt=(
            "Write plain-language user release notes in strict JSON."
        ),
    )

    data = parse_json_response(raw)

    warnings: list[str] = []

    notes: dict[str, list[dict[str, Any]]] = {
        "features": [],
        "fixes": [],
    }

    for section in ("features", "fixes"):

        section_items = data.get(section, [])

        if not isinstance(section_items, list):
            continue

        for item in section_items:

            if not isinstance(item, dict):
                continue

            title = str(
                item.get("title", "")
            ).strip()

            summary = str(
                item.get("summary", "")
            ).strip()

            hashes = validate_commit_hashes(
                item.get("commit_hashes"),
                valid_hashes,
            )

            if not title or not summary:
                continue

            if not hashes:
                warnings.append(
                    f"Removed user note '{title}' because no commit "
                    "hash matched this release."
                )
                continue

            notes[section].append({
                "title": title,
                "summary": summary,
                "commit_hashes": hashes,
            })

    return notes, warnings


# ==========================================
# 15. GENERATE TECHNICAL CHANGELOG
# ==========================================

def generate_tech_changelog_ai(
    release_tag: str,
    classified_df: pd.DataFrame,
) -> tuple[list[dict[str, Any]], list[str]]:

    valid_hashes = set(
        classified_df["commit_hash"].tolist()
    )

    payload = classified_df[
        [
            "commit_hash",
            "category",
            "author",
            "message",
            "files_changed",
        ]
    ].to_dict(orient="records")

    fallback_prompt = (
        "Write an internal technical changelog for {{RELEASE_TAG}} "
        "grouped by category (Feature, Fix, Improvement, Docs, Chore).\n"
        "Keep valid commit_hashes from the provided commits on every entry.\n"
        "Return ONLY valid JSON:\n"
        '{"entries": [{"category": "Feature|Fix|Improvement|Docs|Chore", '
        '"summary": "...", "commit_hashes": ["..."]}]}\n'
        "Commits:\n{{COMMITS_JSON}}"
    )

    prompt = (
        read_prompt_file(
            "tech_changelog.txt",
            fallback_prompt,
        )
        .replace("{{RELEASE_TAG}}", release_tag)
        .replace(
            "{{COMMITS_JSON}}",
            json.dumps(payload, indent=2),
        )
    )

    raw = generate_with_groq(
        prompt=prompt,
        system_prompt=(
            "Write an accurate technical changelog with commit hashes "
            "in strict JSON."
        ),
    )

    data = parse_json_response(raw)

    raw_entries = data.get("entries")

    if not isinstance(raw_entries, list):
        raise ValueError(
            "AI technical changelog did not return an 'entries' list."
        )

    warnings: list[str] = []
    entries: list[dict[str, Any]] = []

    for item in raw_entries:

        if not isinstance(item, dict):
            continue

        cat = str(
            item.get("category", "Chore")
        ).strip()

        if cat not in VALID_CATEGORIES:
            cat = "Chore"

        summary = str(
            item.get("summary", "")
        ).strip()

        hashes = validate_commit_hashes(
            item.get("commit_hashes"),
            valid_hashes,
        )

        if not summary:
            continue

        if not hashes:
            warnings.append(
                f"Removed technical item '{summary}' because no "
                "commit hash matched this release."
            )
            continue

        entries.append({
            "category": cat,
            "summary": summary,
            "commit_hashes": hashes,
        })

    return entries, warnings


# ==========================================
# 16. FORMAT USER RELEASE NOTES
# ==========================================

def format_user_markdown(
    release_tag: str,
    user_notes: dict[str, list[dict[str, Any]]],
) -> str:

    lines = [
        f"# User Release Notes — {release_tag}",
        "",
        "## New Features",
    ]

    if user_notes["features"]:

        for item in user_notes["features"]:

            refs = ", ".join(
                f"`{h}`"
                for h in item["commit_hashes"]
            )

            lines.append(
                f"- **{item['title']}**: "
                f"{item['summary']} ({refs})"
            )

    else:
        lines.append("- No new features in this release.")

    lines.extend([
        "",
        "## Bug Fixes",
    ])

    if user_notes["fixes"]:

        for item in user_notes["fixes"]:

            refs = ", ".join(
                f"`{h}`"
                for h in item["commit_hashes"]
            )

            lines.append(
                f"- **{item['title']}**: "
                f"{item['summary']} ({refs})"
            )

    else:
        lines.append("- No bug fixes in this release.")

    return "\n".join(lines) + "\n"


# ==========================================
# 17. FORMAT TECHNICAL CHANGELOG
# ==========================================

def format_tech_markdown(
    release_tag: str,
    entries: list[dict[str, Any]],
) -> str:

    lines = [
        f"# Technical Changelog — {release_tag}",
        "",
    ]

    for cat in VALID_CATEGORIES:

        cat_items = [
            entry
            for entry in entries
            if entry["category"] == cat
        ]

        if not cat_items:
            continue

        lines.append(f"## {cat}")

        for item in cat_items:

            refs = ", ".join(
                f"`{h}`"
                for h in item["commit_hashes"]
            )

            lines.append(
                f"- {item['summary']} ({refs})"
            )

        lines.append("")

    return "\n".join(lines).strip() + "\n"


# ==========================================
# 18. GENERATE & DISPLAY RELEASE NOTES
# ==========================================

st.divider()

st.subheader("📝 Generate Release Notes")

if filtered_df.empty:

    st.warning(
        f"No commits available for release `{selected_release}`."
    )

elif st.button(
    "🚀 Generate Release Notes",
    type="primary",
):

    with st.spinner(
        "Classifying commits and generating release notes with Groq..."
    ):

        try:

            classified_df = classify_release_commits(
                filtered_df
            )

            user_notes, user_warns = generate_user_notes_ai(
                selected_release,
                classified_df,
            )

            tech_entries, tech_warns = generate_tech_changelog_ai(
                selected_release,
                classified_df,
            )

            st.session_state["notes_bundle"] = {
                "release_tag": selected_release,
                "classified_df": classified_df,
                "user_notes": user_notes,
                "tech_entries": tech_entries,
                "warnings": user_warns + tech_warns,
            }

            st.success(
                "Release notes generated successfully!"
            )

        except GroqConfigurationError as error:

            st.error(
                f"Configuration error: {error}"
            )

        except (json.JSONDecodeError, ValueError) as error:

            st.error(
                f"Invalid AI response: {error}"
            )

        except Exception as error:

            st.error(
                f"Generation failed: {error}"
            )


# ==========================================
# 19. DISPLAY GENERATED RESULTS
# ==========================================

bundle = st.session_state.get("notes_bundle")

if bundle and bundle.get("release_tag") == selected_release:

    classified_df = bundle["classified_df"]

    st.subheader("📈 Category Breakdown")

    category_counts = (
        classified_df["category"]
        .value_counts()
        .reindex(VALID_CATEGORIES, fill_value=0)
        .rename_axis("Category")
        .to_frame("Commits")
    )

    st.bar_chart(
        category_counts,
        width="stretch",
    )

    for warn in bundle.get("warnings", []):
        st.warning(warn)

    user_md = format_user_markdown(
        selected_release,
        bundle["user_notes"],
    )

    tech_md = format_tech_markdown(
        selected_release,
        bundle["tech_entries"],
    )

    tab_user, tab_tech = st.tabs([
        "👤 User Release Notes",
        "🛠️ Technical Changelog",
    ])

    with tab_user:

        st.markdown(user_md)

        st.download_button(
            label="📥 Download User Release Notes (.md)",
            data=user_md,
            file_name=f"user_release_notes_{selected_release}.md",
            mime="text/markdown",
        )

    with tab_tech:

        st.markdown(tech_md)

        st.download_button(
            label="📥 Download Technical Changelog (.md)",
            data=tech_md,
            file_name=f"technical_changelog_{selected_release}.md",
            mime="text/markdown",
        )


# ==========================================
# 20. FOOTER
# ==========================================

st.divider()

st.caption(
    "Release Notes Generator | Built using Python, Pandas and Groq AI"
)
