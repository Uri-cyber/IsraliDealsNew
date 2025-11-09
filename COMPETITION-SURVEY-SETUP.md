# Competition Survey Setup Guide

This guide will help you set up the Competition-Survey-New repository using the automated setup script.

## Quick Setup (Recommended)

If you already have IsraliDealsNew cloned:

```bash
cd IsraliDealsNew
chmod +x setup-competition-survey.sh
./setup-competition-survey.sh
```

The script will automatically:
1. Clone Competition-Survey-New repository (if not already cloned)
2. Copy all project files from IsraliDealsNew
3. Create initial git commit
4. Push to GitHub
5. Install npm dependencies

## Manual Setup

If you prefer to set up manually:

```bash
# 1. Clone both repositories
git clone https://github.com/Uri-cyber/Competition-Survey-New.git
git clone https://github.com/Uri-cyber/IsraliDealsNew.git

# 2. Copy files
cp -r IsraliDealsNew/* Competition-Survey-New/
cp IsraliDealsNew/.gitignore Competition-Survey-New/
cp -r IsraliDealsNew/.bolt Competition-Survey-New/

# 3. Commit and push
cd Competition-Survey-New
git add .
git commit -m "Initial commit: Copy base project structure from IsraliDealsNew"
git push -u origin main

# 4. Install and run
npm install
npm run dev
```

## What's Included

The setup includes:
- ⚛️  React + TypeScript + Vite
- 🎨 Tailwind CSS
- 📱 Responsive components
- 🔧 ESLint configuration
- 📦 Complete dependency setup

## After Setup

Once setup is complete, you can start the development server:

```bash
cd Competition-Survey-New
npm run dev
```

The application will be available at http://localhost:5173

## Repository

- **IsraliDealsNew**: https://github.com/Uri-cyber/IsraliDealsNew
- **Competition-Survey-New**: https://github.com/Uri-cyber/Competition-Survey-New

## Troubleshooting

If you encounter permission errors with the script:
```bash
chmod +x setup-competition-survey.sh
```

If git push fails, make sure you have:
- GitHub authentication configured (SSH keys or Personal Access Token)
- Write access to the Competition-Survey-New repository
