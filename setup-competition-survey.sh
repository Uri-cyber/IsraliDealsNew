#!/bin/bash

# Automated Setup Script for Competition-Survey-New Repository
# This script will clone, configure, and initialize the Competition-Survey-New repo

set -e  # Exit on error

echo "🚀 Starting Competition-Survey-New setup..."
echo ""

# Get the parent directory (one level up from IsraliDealsNew)
PARENT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISRAELI_DEALS_DIR="$PARENT_DIR/IsraliDealsNew"
COMPETITION_SURVEY_DIR="$PARENT_DIR/Competition-Survey-New"

echo "📂 Working directory: $PARENT_DIR"
echo ""

# Clone Competition-Survey-New if it doesn't exist
if [ ! -d "$COMPETITION_SURVEY_DIR" ]; then
    echo "📥 Cloning Competition-Survey-New repository..."
    cd "$PARENT_DIR"
    git clone https://github.com/Uri-cyber/Competition-Survey-New.git
    echo "✅ Repository cloned"
else
    echo "✅ Competition-Survey-New directory already exists"
fi

echo ""
echo "📋 Copying files from IsraliDealsNew to Competition-Survey-New..."

# Copy all files
cp -r "$ISRAELI_DEALS_DIR"/* "$COMPETITION_SURVEY_DIR/"

# Copy hidden files
if [ -f "$ISRAELI_DEALS_DIR/.gitignore" ]; then
    cp "$ISRAELI_DEALS_DIR/.gitignore" "$COMPETITION_SURVEY_DIR/"
fi

if [ -d "$ISRAELI_DEALS_DIR/.bolt" ]; then
    cp -r "$ISRAELI_DEALS_DIR/.bolt" "$COMPETITION_SURVEY_DIR/"
fi

echo "✅ Files copied successfully"
echo ""

# Navigate to Competition-Survey-New
cd "$COMPETITION_SURVEY_DIR"

# Git operations
echo "➕ Adding files to git..."
git add .

echo "💾 Creating commit..."
git commit -m "Initial commit: Copy base project structure from IsraliDealsNew

- Added React + TypeScript + Vite setup
- Added Tailwind CSS configuration
- Included all source files and dependencies"

echo "✅ Commit created"
echo ""

echo "⬆️  Pushing to GitHub..."
git push -u origin main

echo "✅ Pushed to GitHub successfully"
echo ""

# Install dependencies
echo "📦 Installing npm dependencies..."
npm install

echo ""
echo "✨ Setup complete!"
echo ""
echo "🎯 Next steps:"
echo "   cd $COMPETITION_SURVEY_DIR"
echo "   npm run dev"
echo ""
echo "🌐 Repository: https://github.com/Uri-cyber/Competition-Survey-New"
