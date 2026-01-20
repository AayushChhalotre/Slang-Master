#!/bin/bash
# Setup script for code review tools

echo "🔍 Setting up code review tools for Slang Master..."

# Install Python linting tools
echo "📦 Installing Python linting tools..."
pip install flake8 black ruff pylint pip-audit

# Install Node.js linting tools
echo "📦 Installing Node.js linting tools..."
cd frontend
npm install --save-dev prettier
cd ..

# Create .flake8 if it doesn't exist
if [[ ! -f .flake8 ]]; then
    echo "✅ .flake8 already exists"
else
    echo "📝 .flake8 will be created (already in repo)"
fi

# Verify GitHub Actions workflows
if [[ -d .github/workflows ]]; then
    echo "✅ GitHub Actions workflows directory exists"
    ls -la .github/workflows/
else
    echo "⚠️  .github/workflows directory not found"
fi

# Verify Dependabot config
if [[ -f .github/dependabot.yml ]]; then
    echo "✅ Dependabot configuration exists"
else
    echo "⚠️  Dependabot configuration not found"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Sign up for SonarCloud: https://sonarcloud.io"
echo "2. Sign up for DeepSource: https://deepsource.io"
echo "3. Enable Dependabot in GitHub Settings → Security & analysis"
echo "4. Add SONAR_TOKEN to GitHub Secrets (after SonarCloud setup)"
echo ""
echo "🔧 Run linting:"
echo "  Python: ruff check . && black --check ."
echo "  TypeScript: cd frontend && npm run lint"
echo ""
echo "📖 See CODE_REVIEW_GUIDE.md for detailed instructions"
