from pathlib import Path

files = [
    Path.home() / "Downloads" / "technical_changelog_v1.3.0.md",
    Path.home() / "Downloads" / "user_release_notes_v1.3.0.md"
]

for file in files:
    content = file.read_text(encoding="utf-8")

    print(f"\nFILE: {file.name}")
    print("UTF-8 readable:", True)
    print("Contains replacement characters:", "\ufffd" in content)
    print("Contains encoding corruption:", "â€" in content or "â€”" in content)
