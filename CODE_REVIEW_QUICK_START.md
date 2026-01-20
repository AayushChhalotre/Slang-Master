# Code Review Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Enable GitHub Dependabot (2 minutes)

1. Go to your repository on GitHub
2. Click **Settings** → **Security & analysis**
3. Enable:
   - ✅ Dependency graph
   - ✅ Dependabot alerts
   - ✅ Dependabot security updates
4. Done! Dependabot will now automatically check for vulnerabilities

---

### Step 2: Set up SonarCloud (3 minutes)

1. **Sign up**: Go to [sonarcloud.io](https://sonarcloud.io) and sign in with GitHub
2. **Create organization**: Click "Create Organization" (or use existing)
3. **Import project**: 
   - Click "Analyze new project"
   - Select your repository
   - Choose "GitHub Actions" as CI
4. **Get token**:
   - Go to My Account → Security
   - Generate a token
5. **Add to GitHub**:
   - Repository → Settings → Secrets and variables → Actions
   - Add new secret: `SONAR_TOKEN` = (your token from step 4)
6. **Update `sonar-project.properties`**:
   - Replace `your-org-name` with your SonarCloud organization name
7. **Done!** SonarCloud will analyze on every push/PR

---

### Step 3: Set up DeepSource (2 minutes)

1. **Sign up**: Go to [deepsource.io](https://deepsource.io) and sign in with GitHub
2. **Add repository**: Click "Add Repository" → Select your repo
3. **Configure**: DeepSource auto-detects Python and TypeScript
4. **Enable analysis**: Toggle "Activate DeepSource" → Select analyzers
5. **Done!** DeepSource will analyze and create PRs with fixes

---

## ✅ Verification

After setup, you should see:

1. **Dependabot**: 
   - Check Settings → Security & analysis (all enabled)
   - You'll get alerts if vulnerabilities are found

2. **SonarCloud**:
   - Check Actions tab → "SonarCloud Analysis" workflow runs
   - Visit sonarcloud.io to see your project dashboard

3. **DeepSource**:
   - Check DeepSource dashboard for analysis results
   - PRs will have DeepSource comments

4. **GitHub Actions**:
   - Check Actions tab → "Code Review & Quality Checks" runs on PRs
   - See linting results in PR checks

---

## 🎯 What You Get

### Automatic Checks on Every PR:
- ✅ Python code quality (Flake8, Ruff, Black)
- ✅ TypeScript/JavaScript linting (ESLint)
- ✅ Security vulnerability scanning
- ✅ Dependency updates (Dependabot)
- ✅ Code quality metrics (SonarCloud)
- ✅ Auto-fix suggestions (DeepSource)

### Security Alerts:
- ✅ Dependency vulnerabilities
- ✅ Known security issues
- ✅ License compliance

### Code Quality:
- ✅ Code smells detection
- ✅ Code duplication
- ✅ Complexity analysis
- ✅ Coverage tracking (when you add tests)

---

## 📊 Viewing Results

### GitHub
- **Pull Requests**: See checks in PR status
- **Actions Tab**: View workflow runs
- **Security Tab**: See Dependabot alerts

### SonarCloud
- Visit: `https://sonarcloud.io/project/overview?id=your-project-key`
- See quality gate, bugs, vulnerabilities, code smells

### DeepSource
- Visit: `https://deepsource.io/dashboard`
- See issues, auto-fix PRs, metrics

---

## 🔧 Troubleshooting

**Problem**: SonarCloud workflow fails
- **Solution**: Check that `SONAR_TOKEN` is set in GitHub Secrets
- Verify `sonar-project.properties` has correct org name

**Problem**: Dependabot not working
- **Solution**: Ensure `.github/dependabot.yml` exists
- Check that dependency files (requirements.txt, package.json) are in correct locations

**Problem**: GitHub Actions not running
- **Solution**: Check Actions are enabled in repository settings
- Verify workflow files are in `.github/workflows/`

---

## 🎉 You're All Set!

Your code is now being automatically reviewed on every:
- Pull Request
- Push to main branch
- Dependency update

No manual work needed! 🚀
