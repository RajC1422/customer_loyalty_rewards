# Suggested Git commit history

The assignment asks for regular meaningful commits. The ZIP does not fabricate a Git history; create the history yourself in the extracted project folder.

```bash
git init
git add README.md ASSUMPTIONS.md
git commit -m "docs: add project brief and assumptions"

git add app.py requirements.txt .env.example .gitignore
git commit -m "feat: implement Flask app and SQLite data model"

git add templates static
git commit -m "feat: add customer and admin interfaces"

git add tests TEST_PLAN.md
git commit -m "test: add reward redemption and access tests"

git add ARCHITECTURE.md AI_LOG.md GIT_GUIDE.md
git commit -m "docs: document architecture and AI review process"
```

Then create a **public** GitHub repository and push:

```bash
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/customer-loyalty-rewards.git
git push -u origin main
```

Replace the example URL with your real repository URL. Never commit `.env` or a real secret.
