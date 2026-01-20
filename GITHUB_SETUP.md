# GitHub Setup Guide

## Step-by-Step: Push Slang Master to GitHub

### Step 1: Create GitHub Repository

1. Go to [github.com](https://github.com) and sign in
2. Click the **"+"** icon (top right) → **"New repository"**
3. Fill in:
   - **Repository name**: `slang-master` (or any name you prefer)
   - **Description**: "PG-13 Hip-Hop Slang Learning Platform"
   - **Visibility**: Choose **Public** (for free SonarCloud/DeepSource) or **Private**
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Click **"Create repository"**
5. **Copy the repository URL** (you'll need it in Step 3)
   - Example: `https://github.com/YOUR_USERNAME/slang-master.git`

---

### Step 2: Initialize Git Locally

Open PowerShell or Terminal in the `Slang Master` folder and run:

```powershell
# Navigate to project folder
cd "c:\Cursor Projects\Slang Master"

# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit - Slang Master MVP"

# Rename branch to main (if needed)
git branch -M main
```

---

### Step 3: Connect to GitHub and Push

```powershell
# Add GitHub as remote (replace with YOUR repository URL)
git remote add origin https://github.com/YOUR_USERNAME/slang-master.git

# Push to GitHub
git push -u origin main
```

**Note**: You'll be prompted for GitHub credentials:
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (not your password)
  - See "GitHub Personal Access Token" section below if needed

---

### Step 4: Verify

1. Go to your GitHub repository page
2. You should see all your files
3. Check that these important files are there:
   - ✅ `app.py`
   - ✅ `frontend/` folder
   - ✅ `.github/workflows/` folder
   - ✅ `README.md`

---

## 🔑 GitHub Personal Access Token

If you need to create a token (GitHub no longer accepts passwords):

1. Go to GitHub → **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
2. Click **"Generate new token (classic)"**
3. Give it a name: "Slang Master"
4. Select scopes:
   - ✅ `repo` (full control of private repositories)
5. Click **"Generate token"**
6. **Copy the token** (you won't see it again!)
7. Use this token as your password when pushing

---

## ✅ After Pushing to GitHub

Once your code is on GitHub, you can:

1. **Set up SonarCloud** (SonarQube Cloud):
   - Sign in with GitHub
   - Import your repository
   - Add `SONAR_TOKEN` to GitHub Secrets

2. **Set up DeepSource**:
   - Sign in with GitHub
   - Connect your repository

3. **Deploy to Render/Vercel**:
   - Both services can connect to GitHub
   - Automatic deployments on push

4. **Enable Dependabot**:
   - GitHub → Settings → Security & analysis
   - Enable all security features

---

## 🆘 Troubleshooting

**Problem**: "remote origin already exists"
```powershell
# Remove existing remote
git remote remove origin
# Then add it again with correct URL
git remote add origin https://github.com/YOUR_USERNAME/slang-master.git
```

**Problem**: "Authentication failed"
- Use Personal Access Token instead of password
- See "GitHub Personal Access Token" section above

**Problem**: "Permission denied"
- Make sure you have write access to the repository
- Check that the repository URL is correct

---

## 📋 Quick Checklist

- [ ] Created GitHub repository
- [ ] Initialized git locally (`git init`)
- [ ] Added all files (`git add .`)
- [ ] Created initial commit (`git commit`)
- [ ] Added remote origin (`git remote add origin`)
- [ ] Pushed to GitHub (`git push -u origin main`)
- [ ] Verified files are on GitHub
- [ ] Ready to set up SonarCloud/DeepSource!

---

**Once you've pushed to GitHub, come back and we can set up SonarCloud and all the other services!** 🚀
