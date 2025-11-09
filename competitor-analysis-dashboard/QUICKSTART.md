# ⚡ Quick Start Guide

**Get your Competitor Analysis Dashboard running in 5 minutes!**

## 🎯 For Complete Beginners

### Step 1: Get Your API Key (2 minutes)

1. Go to [console.anthropic.com](https://console.anthropic.com/)
2. Sign up or log in
3. Click "API Keys" in the sidebar
4. Click "Create Key"
5. Copy the key (starts with `sk-ant-...`)
6. Keep it safe!

### Step 2: Set Up the Dashboard (2 minutes)

**On Mac/Linux:**

1. Open Terminal
2. Navigate to the dashboard folder:
   ```bash
   cd competitor-analysis-dashboard
   ```
3. Run the setup script:
   ```bash
   ./run_dashboard.sh
   ```
4. When prompted, paste your API key into the `.env` file
5. Run the script again

**On Windows:**

1. Open Command Prompt
2. Navigate to the dashboard folder:
   ```cmd
   cd competitor-analysis-dashboard
   ```
3. Double-click `run_dashboard.bat` OR run:
   ```cmd
   run_dashboard.bat
   ```
4. When prompted, paste your API key into the `.env` file
5. Run the script again

### Step 3: Use the Dashboard (1 minute)

1. Your browser will open automatically
2. Click **"Scrape Competitors Now"** in the sidebar (wait 2-3 min)
3. Click **"Run AI Analysis"** in the sidebar (wait 1-2 min)
4. Explore the insights! 🎉

## 📱 What Each Page Does

- **🏠 Home**: Overview and controls
- **💰 Pricing Monitor**: See how competitors price their products
- **📦 Product Tracker**: Monitor new products and themes
- **🎯 Market Gaps**: Find opportunities (THIS IS THE GOLD!)
- **📢 Marketing Insights**: Learn from competitor strategies
- **📅 Weekly Reports**: Get summarized action items

## 🎓 First-Time Tips

1. **Let it run**: First scrape takes a few minutes
2. **Read Market Gaps**: This page has your product ideas
3. **Check Weekly Reports**: Best summary of what to do next
4. **Run weekly**: Fresh data = fresh insights

## ❓ Common Issues

**Dashboard won't open?**
- Make sure you ran `pip install -r requirements.txt` first
- Check if port 8501 is available
- Try: `streamlit run dashboard.py --server.port 8502`

**No data showing?**
- Did you click "Scrape Competitors Now"?
- Wait for it to finish (check sidebar for status)
- Refresh the page

**API key error?**
- Check `.env` file has: `ANTHROPIC_API_KEY=sk-ant-your-key`
- No quotes needed around the key
- No spaces before or after the `=`

## 🚀 Your First Week

**Day 1**: Set up and run first analysis
**Day 3**: Check what data was collected
**Day 7**: Generate first weekly report
**Week 2+**: Run weekly and track changes

## 💡 Pro Tips

- **Bookmark** `http://localhost:8501` for quick access
- **Schedule** a weekly reminder to run the analysis
- **Export** important reports as CSV for your records
- **Share** insights with your team (just export the reports!)

## 📞 Need More Help?

- Read the full [README.md](README.md)
- Check the Troubleshooting section
- Review your terminal/command prompt for error messages

---

**You're all set!** Start scraping and discover your next winning product idea! 🎯
