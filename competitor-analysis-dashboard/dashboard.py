"""
Competitor Analysis Dashboard - Main Application
A Streamlit dashboard for analyzing competitor data in the geek apparel market
"""

import streamlit as st
import yaml
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

# Import custom modules
import sys
sys.path.append(str(Path(__file__).parent / 'src'))

from scraper import CompetitorScraper
from ai_analyzer import MarketAnalyzer
from data_manager import DataManager
from visualizations import DashboardVisualizations

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Competitor Analysis Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1E88E5;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_config():
    """Load configuration from YAML file"""
    config_path = Path(__file__).parent / 'config' / 'config.yaml'
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


@st.cache_resource
def initialize_components():
    """Initialize scraper, analyzer, and data manager"""
    config = load_config()

    scraper = CompetitorScraper(
        timeout=config['scraping']['timeout_seconds'],
        delay=config['scraping']['delay_between_requests'],
        user_agent=config['scraping']['user_agent']
    )

    try:
        analyzer = MarketAnalyzer(
            model=config['ai_analysis']['model']
        )
    except ValueError as e:
        st.error("⚠️ Claude API key not found! Please set ANTHROPIC_API_KEY in .env file")
        analyzer = None

    data_manager = DataManager()

    return scraper, analyzer, data_manager, config


def main():
    """Main dashboard page"""

    st.markdown('<p class="main-header">🎯 Competitor Analysis Dashboard</p>', unsafe_allow_html=True)
    st.markdown(f"**For:** Geekpsters.com - Geek-themed apparel for programmers and gamers")
    st.markdown("---")

    # Initialize components
    scraper, analyzer, data_manager, config = initialize_components()

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Dashboard Controls")

        st.subheader("📊 Data Collection")

        if st.button("🔄 Scrape Competitors Now", type="primary"):
            with st.spinner("Scraping competitor websites..."):
                scrape_competitors(scraper, data_manager, config)

        st.markdown("---")

        st.subheader("🤖 AI Analysis")

        if analyzer:
            if st.button("🧠 Run AI Analysis"):
                with st.spinner("Analyzing data with Claude AI..."):
                    run_ai_analysis(analyzer, data_manager, config)
        else:
            st.warning("⚠️ AI Analysis unavailable - API key not configured")

        st.markdown("---")

        st.subheader("📅 Data Settings")
        days_back = st.slider("Days of data to show", 1, 90, 7)
        st.session_state.days_back = days_back

        st.markdown("---")

        st.subheader("ℹ️ About")
        st.info("""
        This dashboard helps you:
        - Monitor competitor pricing
        - Track new product launches
        - Identify market gaps
        - Discover opportunities
        - Analyze marketing strategies
        """)

    # Main content area
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "🔄 Recent Activity", "⚙️ Configuration"])

    with tab1:
        show_overview(data_manager, config)

    with tab2:
        show_recent_activity(data_manager)

    with tab3:
        show_configuration(config)


def scrape_competitors(scraper, data_manager, config):
    """Scrape all configured competitors"""
    competitors = config['competitors']
    max_products = config['scraping']['max_products_per_site']

    progress_bar = st.progress(0)
    status_text = st.empty()

    results = {}

    for idx, competitor in enumerate(competitors):
        name = competitor['name']
        url = competitor['url']

        status_text.text(f"Scraping {name}... ({idx + 1}/{len(competitors)})")

        data = scraper.scrape_competitor(name, url, max_products)
        results[name] = data

        # Save data
        if data.get('status') == 'success':
            data_manager.save_competitor_data(name, data)
            st.success(f"✅ {name}: {len(data.get('products', []))} products scraped")
        else:
            st.error(f"❌ {name}: Failed to scrape")

        progress_bar.progress((idx + 1) / len(competitors))

    status_text.text("Scraping complete!")
    st.balloons()


def run_ai_analysis(analyzer, data_manager, config):
    """Run AI analysis on collected data"""
    # Get recent competitor data
    days_back = st.session_state.get('days_back', 7)
    recent_data = data_manager.get_competitor_data(days_back=days_back)

    if not recent_data:
        st.warning("No competitor data found. Please scrape competitors first.")
        return

    # Prepare data for analysis
    competitor_dict = {}
    for entry in recent_data:
        name = entry.get('competitor', 'Unknown')
        if name not in competitor_dict:
            competitor_dict[name] = entry.get('data', {})

    store_niche = config['store']['niche']

    # Run analyses
    with st.spinner("Analyzing market gaps..."):
        gaps = analyzer.analyze_market_gaps(competitor_dict, store_niche)
        data_manager.save_analysis('market_gaps', gaps)
        st.success("✅ Market gaps analyzed")

    with st.spinner("Analyzing pricing strategies..."):
        pricing = analyzer.analyze_pricing_strategy(competitor_dict)
        data_manager.save_analysis('pricing_strategy', pricing)
        st.success("✅ Pricing strategies analyzed")

    with st.spinner("Analyzing marketing strategies..."):
        marketing = analyzer.analyze_marketing_strategies(competitor_dict)
        data_manager.save_analysis('marketing_strategies', marketing)
        st.success("✅ Marketing strategies analyzed")

    with st.spinner("Analyzing product trends..."):
        trends = analyzer.analyze_product_trends(competitor_dict)
        data_manager.save_analysis('product_trends', trends)
        st.success("✅ Product trends analyzed")

    st.balloons()


def show_overview(data_manager, config):
    """Show dashboard overview"""
    st.header("Dashboard Overview")

    # Get recent data
    days_back = st.session_state.get('days_back', 7)
    recent_data = data_manager.get_competitor_data(days_back=days_back)

    if not recent_data:
        st.info("👋 Welcome! Click 'Scrape Competitors Now' in the sidebar to get started.")
        st.markdown("""
        ### Getting Started:
        1. **Scrape Competitor Data**: Click the button in the sidebar
        2. **Run AI Analysis**: After scraping, analyze the data with Claude AI
        3. **Explore Insights**: Navigate to different pages to see detailed analysis
        """)
        return

    # Prepare competitor dict
    competitor_dict = {}
    for entry in recent_data:
        name = entry.get('competitor', 'Unknown')
        if name not in competitor_dict:
            competitor_dict[name] = entry.get('data', {})

    # Get latest analysis
    latest_gaps = data_manager.get_latest_analysis('market_gaps')

    # Show metrics
    viz = DashboardVisualizations()
    metrics = viz.create_metrics_cards(competitor_dict, latest_gaps or {})

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🏢 Competitors Monitored", metrics['total_competitors'])

    with col2:
        st.metric("📦 Total Products", metrics['total_products'])

    with col3:
        st.metric("💰 Avg Price", f"${metrics['avg_price']}")

    with col4:
        st.metric("🎨 Unique Themes", metrics['unique_themes'])

    st.markdown("---")

    # Show visualizations
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Product Count by Competitor")
        fig = viz.create_competitor_product_count(competitor_dict)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Price Range")
        df = data_manager.get_competitor_dataframe(days_back=days_back)
        if not df.empty:
            fig = viz.create_price_comparison(df)
            st.plotly_chart(fig, use_container_width=True)

    # Latest insights
    if latest_gaps:
        st.markdown("---")
        st.subheader("🎯 Latest Market Insights")

        results = latest_gaps.get('results', {})

        if 'priority_recommendations' in results:
            st.markdown("**Top Priority Actions:**")
            for idx, rec in enumerate(results['priority_recommendations'][:5], 1):
                st.markdown(f"{idx}. {rec}")


def show_recent_activity(data_manager):
    """Show recent scraping and analysis activity"""
    st.header("Recent Activity")

    days_back = st.session_state.get('days_back', 7)
    recent_data = data_manager.get_competitor_data(days_back=days_back)

    if not recent_data:
        st.info("No recent activity. Start by scraping competitor data!")
        return

    st.subheader(f"📊 Data Collected (Last {days_back} days)")

    for entry in recent_data[:10]:  # Show last 10 entries
        competitor = entry.get('competitor', 'Unknown')
        timestamp = entry.get('timestamp', '')
        data = entry.get('data', {})

        with st.expander(f"**{competitor}** - {timestamp}"):
            col1, col2 = st.columns(2)

            with col1:
                st.metric("Products Found", len(data.get('products', [])))
                st.metric("Status", data.get('status', 'unknown'))

            with col2:
                pricing = data.get('pricing_strategy', {})
                if 'price_range' in pricing:
                    range_info = pricing['price_range']
                    st.metric("Price Range",
                             f"${range_info.get('min', 0):.2f} - ${range_info.get('max', 0):.2f}")


def show_configuration(config):
    """Show current configuration"""
    st.header("⚙️ Configuration")

    st.subheader("🏪 Your Store")
    st.info(f"""
    **Name:** {config['store']['name']}
    **URL:** {config['store']['url']}
    **Niche:** {config['store']['niche']}
    """)

    st.subheader("🎯 Monitored Competitors")
    for competitor in config['competitors']:
        with st.expander(f"**{competitor['name']}**"):
            st.write(f"**URL:** {competitor['url']}")
            st.write(f"**Focus:** {competitor['focus']}")

    st.subheader("🤖 AI Analysis Settings")
    st.info(f"""
    **Model:** {config['ai_analysis']['model']}
    **Max Tokens:** {config['ai_analysis']['max_tokens']}
    **Temperature:** {config['ai_analysis']['temperature']}
    """)

    st.subheader("🔧 Scraping Settings")
    st.info(f"""
    **Max Products per Site:** {config['scraping']['max_products_per_site']}
    **Timeout:** {config['scraping']['timeout_seconds']} seconds
    **Delay Between Requests:** {config['scraping']['delay_between_requests']} seconds
    """)

    st.markdown("---")
    st.info("💡 **Tip:** Edit `config/config.yaml` to customize these settings")


if __name__ == "__main__":
    main()
