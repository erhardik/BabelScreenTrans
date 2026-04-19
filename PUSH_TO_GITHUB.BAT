@echo off
:: PUSH_TO_GITHUB.BAT
:: This batch file helps you push the BabelScreen repository to GitHub
:: After you have created the repository on GitHub.com

echo.
echo ============================================================
echo  BabelScreen - Push to GitHub Helper
echo ============================================================
echo.

:: Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo Error: Git is not installed or not in PATH.
    echo Please install Git from https://git-scm.com/ and try again.
    pause
    exit /b 1
)

:: Ask for the GitHub repository URL
set /p repo_url=Enter your GitHub repository URL (e.g., https://github.com/yourusername/BabelScreen.git): 

if "%repo_url%"=="" (
    echo Error: Repository URL cannot be empty.
    pause
    exit /b 1
)

:: Add the remote origin
git remote add origin %repo_url%
if errorlevel 1 (
    echo Error: Failed to add remote origin. It might already exist.
    echo You can remove it first with: git remote remove origin
    pause
    exit /b 1
)

:: Set the main branch name (assuming master, but we can check)
git branch -M main

:: Push to GitHub
echo.
echo Pushing to GitHub...
git push -u origin main
if errorlevel 1 (
    echo.
    echo Error: Failed to push to GitHub.
    echo This might be due to authentication issues.
    echo Please ensure you have the correct permissions and that your credentials are set up.
    echo If you have 2FA enabled, you may need to use a personal access token.
    echo.
    echo For help, see: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  SUCCESS! Your code has been pushed to GitHub.
echo ============================================================
echo.
echo Your repository is now live at: %repo_url%
echo.
echo Thank you for contributing to the future of entertainment accessibility!
echo.
pause