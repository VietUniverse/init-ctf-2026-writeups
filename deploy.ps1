# Push repo này lên GitHub rồi bật Pages.
# Chạy trong PowerShell tại thư mục project: .\deploy.ps1 -Remote https://github.com/<username>/<repo>.git

param(
  [Parameter(Mandatory = $true)][string]$Remote,
  [string]$Message = "InIt CTF 2026 writeups"
)

if (-not (Test-Path ".git")) { git init }

git add .
git commit -m $Message
git branch -M main

$existing = git remote 2>$null
if ($existing -contains "origin") { git remote set-url origin $Remote } else { git remote add origin $Remote }

git push -u origin main

Write-Host ""
Write-Host "Xong. Vào Settings -> Pages -> Source: GitHub Actions để bật site." -ForegroundColor Green

