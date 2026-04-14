#!/bin/bash

# V75 Trading Bot - GitHub Upload Script

echo "=========================================="
echo "V75 Trading Bot - GitHub Upload"
echo "=========================================="
echo ""

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    echo "✓ Git initialized"
else
    echo "✓ Git already initialized"
fi

# Add all files
echo ""
echo "Adding files to git..."
git add .

# Show status
echo ""
echo "Files to be committed:"
git status --short

# Commit
echo ""
read -p "Enter commit message (default: 'Initial commit'): " commit_msg
commit_msg=${commit_msg:-"Initial commit"}

git commit -m "$commit_msg"
echo "✓ Files committed"

# Add remote
echo ""
echo "Your GitHub repository URL is: https://github.com/Owen2space/v75bot.git"
echo ""
read -p "Press Enter to add this remote, or Ctrl+C to cancel..."

git remote add origin https://github.com/Owen2space/v75bot.git

# Set branch to main
git branch -M main

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
git push -u origin main

echo ""
echo "=========================================="
echo "✓ Upload complete!"
echo "=========================================="
echo ""
echo "Your repository: https://github.com/Owen2space/v75bot"
echo ""
