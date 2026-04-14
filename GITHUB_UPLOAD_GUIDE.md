# GitHub Upload Guide

## Quick Upload (Windows)

Simply double-click: `upload_to_github.bat`

Or run in terminal:
```bash
./upload_to_github.bat
```

## Manual Upload

If you prefer to do it manually:

### 1. Initialize Git (if not already done)
```bash
git init
```

### 2. Add all files
```bash
git add .
```

### 3. Commit
```bash
git commit -m "Initial commit"
```

### 4. Add remote repository
```bash
git remote add origin https://github.com/Owen2space/v75bot.git
```

### 5. Set branch to main
```bash
git branch -M main
```

### 6. Push to GitHub
```bash
git push -u origin main
```

## What Gets Uploaded

✅ Uploaded:
- Source code (src/)
- Configuration files (config/)
- UI files (ui/)
- Documentation (*.md)
- Tests (tests/)
- Requirements (requirements.txt)

❌ Not uploaded (in .gitignore):
- .env (credentials)
- logs/ (trading logs)
- data/ (market data)
- __pycache__/ (Python cache)

## After Upload

Your repository will be available at:
https://github.com/Owen2space/v75bot

## Troubleshooting

### "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/Owen2space/v75bot.git
```

### "failed to push"
Make sure the repository exists on GitHub first:
1. Go to https://github.com/Owen2space/v75bot
2. If it doesn't exist, create it on GitHub
3. Then run the push command again

### Authentication required
You may need to:
1. Use GitHub Personal Access Token
2. Or configure SSH keys
3. Follow GitHub's authentication prompts
