# Taskmaster — GitHub Setup Script (PowerShell)
# Run this once from the Taskmaster folder to publish your brand site to GitHub Pages
# Prerequisites: Git installed, GitHub CLI (gh) installed, or use the manual steps below.

param(
    [string]$GitHubUsername = "",
    [string]$RepoName = "taskmaster"
)

if ($GitHubUsername -eq "") {
    $GitHubUsername = Read-Host "Enter your GitHub username"
}

Write-Host ""
Write-Host "Setting up Taskmaster GitHub repository..." -ForegroundColor White

# 1. Initialize git
git init
git branch -M main
git add .
git commit -m "feat: initial Taskmaster brand guidelines site"

Write-Host "Git repository initialized." -ForegroundColor Green

# 2. Create GitHub repo and push (requires GitHub CLI — https://cli.github.com)
if (Get-Command gh -ErrorAction SilentlyContinue) {
    Write-Host "Creating GitHub repository via GitHub CLI..."
    gh repo create $RepoName --public --source=. --remote=origin --push
    Write-Host "Repository created and pushed." -ForegroundColor Green

    # 3. Enable GitHub Pages on main branch / root
    gh api repos/$GitHubUsername/$RepoName/pages `
        --method POST `
        --field source='{"branch":"main","path":"/"}' `
        2>$null

    Write-Host ""
    Write-Host "GitHub Pages enabled!" -ForegroundColor Green
    Write-Host "Your site will be live at: https://$GitHubUsername.github.io/$RepoName" -ForegroundColor Cyan
    Write-Host "(It may take 1-2 minutes to go live.)" -ForegroundColor Gray
}
else {
    Write-Host ""
    Write-Host "GitHub CLI not found. To finish setup, run these commands:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "  1. Create a new repo at: https://github.com/new" -ForegroundColor White
    Write-Host "     Name it: $RepoName | Set it to Public" -ForegroundColor White
    Write-Host ""
    Write-Host "  2. Then run in this folder:" -ForegroundColor White
    Write-Host "     git remote add origin https://github.com/$GitHubUsername/$RepoName.git" -ForegroundColor Cyan
    Write-Host "     git push -u origin main" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  3. In GitHub repo settings > Pages > Source: Deploy from branch > main / root" -ForegroundColor White
    Write-Host ""
    Write-Host "  Your site will then be at: https://$GitHubUsername.github.io/$RepoName" -ForegroundColor Cyan
}
