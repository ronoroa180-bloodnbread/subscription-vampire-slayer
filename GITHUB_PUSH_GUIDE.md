# 🚀 PUSH TO GITHUB — STEP-BY-STEP GUIDE

## Prerequisites
- Git installed on your machine
- GitHub account (https://github.com)

---

## Step 1: Create a GitHub Repository

1. Go to https://github.com/new
2. Enter Repository Name: `subscription-vampire-slayer`
3. Add Description: "Full-stack web app for tracking and managing subscriptions"
4. Choose **Public** (so others can see it) or **Private**
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

---

## Step 2: Initialize Git in Your Project

Open PowerShell in your project directory and run:

```powershell
cd "c:\Users\Adarsh pandey\OneDrive - Vidyalankar Institute of Technology\Desktop\Credit transfer project\subscription-vampire-slayer"

git init
```

---

## Step 3: Add All Files to Git

```powershell
git add .
```

Verify files are staged:
```powershell
git status
```

You should see files listed under "Changes to be committed"

---

## Step 4: Create Initial Commit

```powershell
git commit -m "Initial commit: Full-stack subscription management app with Flask backend and Bootstrap frontend"
```

---

## Step 5: Connect to Remote Repository

Replace `YOUR_USERNAME` with your actual GitHub username:

```powershell
git remote add origin https://github.com/YOUR_USERNAME/subscription-vampire-slayer.git
```

Verify the remote was added:
```powershell
git remote -v
```

---

## Step 6: Push to GitHub

First time push (set upstream):
```powershell
git branch -M main
git push -u origin main
```

Enter your GitHub credentials when prompted.

---

## Step 7: Verify on GitHub

1. Go to https://github.com/YOUR_USERNAME/subscription-vampire-slayer
2. You should see all your files there!
3. README.md will be displayed as the repo description

---

## 📝 Subsequent Commits & Pushes

After making changes:

```powershell
# See what changed
git status

# Stage changes
git add .

# Commit with message
git commit -m "Description of changes"

# Push to GitHub
git push origin main
```

---

## 🔑 Authentication Issues?

If you get authentication errors:

### Option A: Use GitHub CLI (Recommended)
```powershell
gh auth login
# Follow the prompts to authenticate
```

### Option B: Use Personal Access Token
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate a new token (select `repo` scope)
3. Use token as password when Git prompts

### Option C: SSH Keys
```powershell
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to GitHub SSH Keys in Settings
# Then use SSH URL instead: git@github.com:YOUR_USERNAME/subscription-vampire-slayer.git
```

---

## 📂 .gitignore Check

The project already has `.gitignore` to exclude:
- ✅ `__pycache__/` — Python cache
- ✅ `subscriptions.db` — Local database
- ✅ `venv/` — Virtual environment
- ✅ `.vscode/` — IDE settings
- ✅ `.env` — Environment variables

Only necessary files will be pushed.

---

## 🎯 What Gets Pushed

**Will be pushed:**
- ✅ `app.py` — Backend Flask API
- ✅ `run.py` — Main entry point
- ✅ `requirements.txt` — Python dependencies
- ✅ `README.md` — Documentation
- ✅ `.gitignore` — Git ignore rules
- ✅ `static/index.html` — Frontend
- ✅ `static/styles.css` — Styling
- ✅ `static/script.js` — Client-side logic

**Will NOT be pushed:**
- ❌ `subscriptions.db` — Local database (user data)
- ❌ `venv/` — Virtual environment
- ❌ `__pycache__/` — Python cache
- ❌ `.vscode/` — IDE configuration

---

## 📊 Repository Structure on GitHub

Your repository will look like:
```
subscription-vampire-slayer/
├── app.py
├── run.py
├── requirements.txt
├── README.md
├── .gitignore
└── static/
    ├── index.html
    ├── styles.css
    └── script.js
```

---

## 🔗 Share Your Repository

Once pushed, you can share the link:
```
https://github.com/YOUR_USERNAME/subscription-vampire-slayer
```

---

## 📱 Clone on Another Machine

Anyone (including you on another computer) can clone the repo:

```powershell
git clone https://github.com/YOUR_USERNAME/subscription-vampire-slayer.git
cd subscription-vampire-slayer
pip install -r requirements.txt
python run.py
```

---

## ⭐ Optional: Add to Your Portfolio

1. **Add to LinkedIn**: Share the GitHub link on your profile
2. **Add to Resume**: List the project with tech stack
3. **Add GitHub Badge**: In README, add:
   ```markdown
   [![GitHub](https://img.shields.io/badge/GitHub-View%20Repository-black?logo=github)](https://github.com/YOUR_USERNAME/subscription-vampire-slayer)
   ```

---

## 🎓 Common Git Commands

```powershell
# Check status
git status

# See commit history
git log --oneline

# Undo last commit (keep changes)
git reset --soft HEAD~1

# See what changed
git diff

# Switch branches
git checkout branch-name

# Create new branch
git checkout -b feature/new-feature

# Delete local branch
git branch -d branch-name
```

---

## 🆘 Need Help?

- GitHub Docs: https://docs.github.com
- Git Tutorial: https://git-scm.com/book/en/v2
- GitHub CLI: https://cli.github.com

---

**Congratulations! Your project is now on GitHub! 🎉**
