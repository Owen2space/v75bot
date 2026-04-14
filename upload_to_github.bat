@echo off
REM V75 Trading Bot - GitHub Upload Script

echo ==========================================
echo V75 Trading Bot - GitHub Upload
echo ==========================================
echo.

REM Check if git is initialized
if not exist ".git" (
    echo Initializing git repository...
    git init
    echo [OK] Git initialized
) else (
    echo [OK] Git already initialized
)

REM Add all files
echo.
echo Adding files to git...
git add .

REM Show status
echo.
echo Files to be committed:
git status --short

REM Commit
echo.
set /p commit_msg="Enter commit message (default: Initial commit): "
if "%commit_msg%"=="" set commit_msg=Initial commit

git commit -m "%commit_msg%"
echo [OK] Files committed

REM Add remote
echo.
echo Your GitHub repository URL is: https://github.com/Owen2space/v75bot.git
echo.
pause

git remote add origin https://github.com/Owen2space/v75bot.git

REM Set branch to main
git branch -M main

REM Push to GitHub
echo.
echo Pushing to GitHub...
git push -u origin main

echo.
echo ==========================================
echo [OK] Upload complete!
echo ==========================================
echo.
echo Your repository: https://github.com/Owen2space/v75bot
echo.
pause
