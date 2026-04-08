#!/bin/bash

# GitHub Setup Helper Script
# This script helps you push your repository to GitHub

echo "=========================================="
echo "  Battery Analysis Agent - GitHub Setup"
echo "=========================================="
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "❌ Error: Git repository not initialized"
    echo "   Run: git init"
    exit 1
fi

# Get current branch
CURRENT_BRANCH=$(git branch --show-current)
echo "📍 Current branch: $CURRENT_BRANCH"
echo ""

# Check if remote already exists
REMOTE_EXISTS=$(git remote -v | grep origin || echo "")

if [ -z "$REMOTE_EXISTS" ]; then
    echo "🔗 No remote repository configured."
    echo ""
    echo "Steps to set up GitHub repository:"
    echo "1. Create a new repository on GitHub (https://github.com/new)"
    echo "   - Name: battery-analysis-agent"
    echo "   - Description: LLM-based agentic system for battery performance analysis"
    echo "   - Keep it empty (don't initialize with README, .gitignore, or license)"
    echo ""
    echo "2. Copy the repository URL (SSH or HTTPS)"
    echo "   - SSH: git@github.com:username/battery-analysis-agent.git"
    echo "   - HTTPS: https://github.com/username/battery-analysis-agent.git"
    echo ""
    read -p "Enter your GitHub repository URL: " REPO_URL
    
    if [ -z "$REPO_URL" ]; then
        echo "❌ No URL provided. Exiting."
        exit 1
    fi
    
    echo ""
    echo "Adding remote repository..."
    git remote add origin "$REPO_URL"
    echo "✓ Remote added: $REPO_URL"
else
    echo "✓ Remote repository already configured:"
    git remote -v | grep origin
fi

echo ""
echo "=========================================="
echo "  Ready to Push!"
echo "=========================================="
echo ""

# Show git status
echo "📊 Git Status:"
git status --short
echo ""

# Show commits
echo "📝 Recent Commits:"
git log --oneline -5
echo ""

# Ask if user wants to push
read -p "Do you want to push to GitHub now? (y/n): " CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo ""
    echo "Skipping push. When ready, run:"
    echo "  git push -u origin main"
    echo "  git push -u origin dev"
    exit 0
fi

echo ""
echo "🚀 Pushing to GitHub..."
echo ""

# Push main branch
if [ "$CURRENT_BRANCH" = "dev" ]; then
    git checkout main
fi

echo "Pushing main branch..."
if git push -u origin main; then
    echo "✓ Main branch pushed successfully"
else
    echo "❌ Failed to push main branch"
    exit 1
fi

echo ""
echo "Pushing dev branch..."
git checkout dev

if git push -u origin dev; then
    echo "✓ Dev branch pushed successfully"
else
    echo "❌ Failed to push dev branch"
    exit 1
fi

echo ""
echo "=========================================="
echo "  ✅ Success!"
echo "=========================================="
echo ""
echo "Your repository is now on GitHub!"
echo ""
echo "Next steps:"
echo "1. Visit your repository: $(git config --get remote.origin.url | sed 's/\.git$//')"
echo "2. Add a repository description and topics"
echo "3. Set up branch protection rules (optional)"
echo "4. Start developing on the dev branch"
echo ""
echo "To create your first Pull Request:"
echo "  1. Make changes on dev branch"
echo "  2. Commit: git commit -m 'Your changes'"
echo "  3. Push: git push origin dev"
echo "  4. Open PR on GitHub: dev → main"
echo ""
echo "Happy coding! 🔋⚡"
