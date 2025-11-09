# 🎯 Competitor Analysis Dashboard

A powerful **Python Streamlit dashboard** for analyzing competitor data in the geek apparel market. Built specifically for **Geekpsters.com** to monitor competitors, identify market gaps, and discover product opportunities.

## ✨ Features

- **🔍 Web Scraping**: Automatically scrapes competitor websites for product data, pricing, and marketing info
- **🤖 AI Analysis**: Uses Claude API to analyze data and identify market opportunities
- **📊 Interactive Visualizations**: Price comparisons, trend charts, and opportunity maps
- **💾 Data Storage**: Stores all data locally in JSON/CSV with timestamps
- **📅 Weekly Reports**: Generates actionable reports with top 5 market gaps and recommendations
- **🎨 Multi-Page Dashboard**:
  - **Pricing Monitor**: Track competitor pricing strategies
  - **Product Tracker**: Monitor new launches and themes
  - **Market Gaps Analysis**: Discover underserved niches
  - **Marketing Insights**: Analyze competitor marketing tactics
  - **Weekly Reports**: Comprehensive analysis summaries

## 📋 Prerequisites

- Python 3.8 or higher
- Anthropic API key (get one at [console.anthropic.com](https://console.anthropic.com/))
- Basic terminal knowledge (just a few simple commands!)

## 🚀 Quick Start Guide

### Step 1: Install Python

If you don't have Python installed:

**Windows:**
1. Download from [python.org](https://www.python.org/downloads/)
2. Run installer and check "Add Python to PATH"

**Mac:**
```bash
brew install python3
```

**Linux:**
```bash
sudo apt-get install python3 python3-pip
```

### Step 2: Set Up the Dashboard

1. **Open Terminal/Command Prompt** and navigate to the dashboard folder:

```bash
cd competitor-analysis-dashboard
```

2. **Install required packages** (one-time setup):

```bash
pip install -r requirements.txt
```

3. **Set up your API key**:

Create a file called `.env` in the dashboard folder and add your Claude API key:

```bash
# Copy the example file
cp .env.example .env
```

Then edit `.env` and replace `your_api_key_here` with your actual Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### Step 3: Configure Competitors (Optional)

Edit `config/config.yaml` to customize:
- Competitor URLs to monitor
- Scraping settings
- Your store information

### Step 4: Launch the Dashboard

Run this simple command:

```bash
streamlit run dashboard.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

**That's it!** 🎉

## 📖 How to Use

### First Time Setup

1. **Launch the dashboard** (see Step 4 above)
2. **Click "Scrape Competitors Now"** in the sidebar
   - Wait 2-3 minutes while it collects data
3. **Click "Run AI Analysis"** in the sidebar
   - Claude will analyze the data (takes 1-2 minutes)
4. **Explore the insights** using the navigation menu

### Regular Usage

**Weekly Workflow:**

1. **Monday Morning**:
   - Run "Scrape Competitors" to get fresh data
   - Run "AI Analysis" to get insights

2. **Review Each Page**:
   - **Pricing Monitor**: Check if competitors changed prices
   - **Product Tracker**: See what new products launched
   - **Market Gaps**: Identify opportunities
   - **Marketing Insights**: Learn from competitor tactics
   - **Weekly Reports**: Generate summary report

3. **Take Action**:
   - Use insights to plan new products
   - Adjust your pricing strategy
   - Improve marketing messaging

## 🗂️ Project Structure

```
competitor-analysis-dashboard/
├── dashboard.py              # Main dashboard app
├── config/
│   └── config.yaml          # Configuration file
├── data/                    # All data stored here
│   ├── competitors/         # Scraped data (JSON + CSV)
│   ├── analysis/           # AI analysis results
│   └── reports/            # Weekly reports
├── src/                    # Core modules
│   ├── scraper.py         # Web scraping logic
│   ├── ai_analyzer.py     # Claude AI analysis
│   ├── data_manager.py    # Data storage/retrieval
│   └── visualizations.py  # Charts and graphs
├── pages/                 # Dashboard pages
│   ├── 1_Pricing_Monitor.py
│   ├── 2_Product_Tracker.py
│   ├── 3_Market_Gaps_Analysis.py
│   ├── 4_Marketing_Insights.py
│   └── 5_Weekly_Reports.py
├── requirements.txt       # Python dependencies
├── .env                  # Your API key (create this)
└── README.md            # This file
```

## ⚙️ Configuration

### Adding/Removing Competitors

Edit `config/config.yaml`:

```yaml
competitors:
  - name: "Competitor Name"
    url: "https://competitor-website.com"
    focus: "What they specialize in"
```

### Adjusting Scraping Settings

```yaml
scraping:
  max_products_per_site: 50    # Products to scrape per site
  timeout_seconds: 30           # Request timeout
  delay_between_requests: 2     # Politeness delay
```

### AI Analysis Settings

```yaml
ai_analysis:
  model: "claude-3-5-sonnet-20241022"
  max_tokens: 4000
  temperature: 0.7
```

## 📊 Understanding the Data

### Data Storage

All data is stored locally in the `data/` folder:

- **Competitors**: Raw scraped data with timestamps
- **Analysis**: AI insights and recommendations
- **Reports**: Weekly summary reports

### Data Formats

- **JSON**: Full data with metadata
- **CSV**: Easy to open in Excel/Sheets
- **Markdown**: Reports in readable format

## 🔧 Troubleshooting

### Dashboard won't start

**Error: "streamlit: command not found"**
```bash
pip install --upgrade streamlit
```

**Error: "No module named 'anthropic'"**
```bash
pip install -r requirements.txt
```

### API Key Issues

**Error: "ANTHROPIC_API_KEY not found"**
1. Make sure `.env` file exists
2. Check the API key is on a line like: `ANTHROPIC_API_KEY=sk-ant-...`
3. Restart the dashboard after adding the key

### Scraping Issues

**Error: "Failed to scrape"**
- Some websites block scrapers
- Try increasing `timeout_seconds` in config
- Some sites may require manual checking

**Not finding products**
- Generic scraper may not work on all sites
- Products may be in different HTML structure
- Check the `data/competitors/` folder for what was captured

### Browser Not Opening

If the browser doesn't auto-open:
1. Look for the URL in the terminal (usually `http://localhost:8501`)
2. Copy and paste it into your browser

## 💡 Tips & Best Practices

### Getting the Most Value

1. **Run weekly**: Fresh data = fresh insights
2. **Track changes**: Compare reports over time
3. **Act on insights**: Use the recommendations!
4. **Customize competitors**: Focus on your closest competitors

### Maximizing AI Analysis

- More data = better insights (let it collect for a few weeks)
- Review "Market Gaps" page for product ideas
- Use "Priority Recommendations" as action items

### Data Management

- Data auto-saves with timestamps
- Old data (90+ days) can be cleaned up
- Export important reports as CSV/JSON

## 🎨 Customization

### Changing Colors/Theme

Edit the CSS in `dashboard.py`:

```python
st.markdown("""
<style>
    .main-header {
        color: #YOUR_COLOR;
    }
</style>
""", unsafe_allow_html=True)
```

### Adding New Competitors

Just edit `config/config.yaml` and restart the dashboard!

### Modifying Analysis Focus

Edit `config/config.yaml` under `ai_analysis.focus_areas` to target specific themes.

## 📈 Example Workflow

**Week 1: Setup**
```bash
# Install and configure
pip install -r requirements.txt
streamlit run dashboard.py
# Scrape + analyze in dashboard
```

**Week 2-4: Collect Data**
- Run scraper weekly
- Watch trends develop
- Identify patterns

**Week 5+: Act on Insights**
- Review market gaps
- Launch products based on opportunities
- Adjust pricing strategy
- Improve marketing

## 🚨 Important Notes

### Web Scraping Ethics

- The scraper is respectful (delays between requests)
- Only scrapes public data
- Some sites may still block automated access
- Always respect robots.txt

### API Costs

- Claude API has usage costs
- Running full analysis ≈ $0.50-$2 per run
- Monitor usage at [console.anthropic.com](https://console.anthropic.com/)

### Data Privacy

- All data stored locally on your computer
- No data sent anywhere except Anthropic API
- Delete old data regularly if privacy is a concern

## 🤝 Support

### Need Help?

1. Check the **Troubleshooting** section above
2. Review error messages in the terminal
3. Make sure all prerequisites are installed

### Common Questions

**Q: How often should I scrape?**
A: Weekly is ideal. Daily is overkill for most use cases.

**Q: Can I add my own store's data?**
A: Yes! Edit `config/config.yaml` and add your store as a "competitor"

**Q: Is this legal?**
A: Scraping public data is generally legal, but always respect rate limits and terms of service.

**Q: Can I use a different AI model?**
A: Yes, edit the model in `config/config.yaml`. Supported: claude-3-5-sonnet, claude-3-opus, claude-3-haiku

## 📝 Updates & Maintenance

### Updating Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Backing Up Data

```bash
# Copy the entire data folder
cp -r data/ backup-data-$(date +%Y%m%d)/
```

## 🎯 Next Steps

Once you're comfortable with the dashboard:

1. **Set up a weekly reminder** to scrape and analyze
2. **Create a product backlog** from Market Gaps
3. **Track competitor pricing** monthly
4. **Use insights** to inform your product roadmap

## 📄 License

This is a custom tool built for Geekpsters.com. Use and modify as needed for your business!

---

**Happy analyzing!** 🚀

Remember: The best insights come from consistent data collection over time. Make this part of your weekly routine!
