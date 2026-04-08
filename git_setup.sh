#!/bin/bash

# Git setup script for Battery Analysis Agent

echo "Setting up git repository..."

# Configure git (update these with your details)
git config user.name "Battery Analysis Team"
git config user.email "team@example.com"

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Battery Analysis Agent v1.0

- Base agent implementation with tool-based analysis
- 4 core analysis tools (revenue, price, dispatch, SOC)
- Command-line interface
- Comprehensive documentation
- Unit tests
- Example outputs

This is the working base model (v1.0) that will be enhanced in future versions."

# Create dev branch
git checkout -b dev

echo "✓ Git repository initialized"
echo "✓ Main branch with initial commit"
echo "✓ Dev branch created and checked out"
echo ""
echo "Next steps:"
echo "1. Update git config with your details: git config user.email 'your@email.com'"
echo "2. Add remote: git remote add origin <your-repo-url>"
echo "3. Push to remote: git push -u origin main && git push -u origin dev"
