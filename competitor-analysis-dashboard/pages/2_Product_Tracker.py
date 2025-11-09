"""
Product Tracker Page
Monitor new product launches and track product themes
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime, timedelta
from collections import Counter

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_manager import DataManager
from visualizations import DashboardVisualizations

st.set_page_config(page_title="Product Tracker", page_icon="📦", layout="wide")

st.title("📦 Product Tracker")
st.markdown("Monitor new product launches and analyze product themes")
st.markdown("---")

# Initialize
data_manager = DataManager()
viz = DashboardVisualizations()

# Settings
days_back = st.sidebar.slider("Days to analyze", 1, 90, 30)
show_new_only = st.sidebar.checkbox("Show only new products (last 7 days)", value=False)

# Get data
df = data_manager.get_competitor_dataframe(days_back=days_back)
latest_trends = data_manager.get_latest_analysis('product_trends')

if df.empty:
    st.info("📦 No product data available. Start by scraping competitors from the main dashboard.")
    st.stop()

# Convert scraped_date to datetime
if 'scraped_date' in df.columns:
    df['scraped_date'] = pd.to_datetime(df['scraped_date'])
    df['scrape_date_only'] = df['scraped_date'].dt.date

# Filter for new products if requested
if show_new_only and 'scraped_date' in df.columns:
    cutoff_date = datetime.now() - timedelta(days=7)
    df = df[df['scraped_date'] >= cutoff_date]

# Summary metrics
st.header("📊 Product Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Products", len(df))

with col2:
    st.metric("Competitors", df['competitor'].nunique())

with col3:
    # Count products with themes
    products_with_themes = df[df['themes'].apply(lambda x: len(x) > 0 if isinstance(x, list) else False)]
    st.metric("Products with Themes", len(products_with_themes))

with col4:
    # Calculate unique themes
    all_themes = []
    for themes_list in df['themes']:
        if isinstance(themes_list, list):
            all_themes.extend(themes_list)
    st.metric("Unique Themes", len(set(all_themes)))

st.markdown("---")

# Product launch timeline
if 'scrape_date_only' in df.columns:
    st.header("📅 Product Launch Timeline")

    products_per_day = df.groupby(['scrape_date_only', 'competitor']).size().reset_index(name='count')

    import plotly.express as px
    fig = px.bar(products_per_day, x='scrape_date_only', y='count', color='competitor',
                title='Products Discovered by Date',
                labels={'scrape_date_only': 'Date', 'count': 'Products Found'})

    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Theme analysis
st.header("🎨 Theme Analysis")

# Extract and count all themes
theme_counter = Counter()
theme_by_category = {'programming': Counter(), 'gaming': Counter(),
                     'framework': Counter(), 'culture': Counter()}

for themes_list in df['themes']:
    if isinstance(themes_list, list):
        for theme in themes_list:
            theme_counter[theme] += 1

            # Categorize theme
            if ':' in theme:
                category, name = theme.split(':', 1)
                if category in theme_by_category:
                    theme_by_category[category][name] += 1

col1, col2 = st.columns(2)

with col1:
    st.subheader("Most Common Themes (All Categories)")
    if theme_counter:
        top_themes = theme_counter.most_common(15)
        theme_df = pd.DataFrame(top_themes, columns=['Theme', 'Count'])

        import plotly.express as px
        fig = px.bar(theme_df, x='Theme', y='Count',
                    title='Top 15 Themes Across All Products')
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No themes found in the data")

with col2:
    st.subheader("Theme Categories Distribution")
    fig_pie = viz.create_theme_category_breakdown(df)
    st.plotly_chart(fig_pie, use_container_width=True)

# Show top themes by category
st.subheader("🔍 Top Themes by Category")

tab1, tab2, tab3, tab4 = st.tabs(["💻 Programming", "🎮 Gaming", "🛠️ Frameworks", "🌟 Culture"])

with tab1:
    if theme_by_category['programming']:
        prog_df = pd.DataFrame(theme_by_category['programming'].most_common(10),
                              columns=['Language', 'Count'])
        st.dataframe(prog_df, use_container_width=True, hide_index=True)
    else:
        st.info("No programming themes found")

with tab2:
    if theme_by_category['gaming']:
        gaming_df = pd.DataFrame(theme_by_category['gaming'].most_common(10),
                                columns=['Gaming Theme', 'Count'])
        st.dataframe(gaming_df, use_container_width=True, hide_index=True)
    else:
        st.info("No gaming themes found")

with tab3:
    if theme_by_category['framework']:
        framework_df = pd.DataFrame(theme_by_category['framework'].most_common(10),
                                   columns=['Framework/Tool', 'Count'])
        st.dataframe(framework_df, use_container_width=True, hide_index=True)
    else:
        st.info("No framework themes found")

with tab4:
    if theme_by_category['culture']:
        culture_df = pd.DataFrame(theme_by_category['culture'].most_common(10),
                                 columns=['Culture Theme', 'Count'])
        st.dataframe(culture_df, use_container_width=True, hide_index=True)
    else:
        st.info("No culture themes found")

st.markdown("---")

# AI Trend Analysis
if latest_trends:
    st.header("🤖 AI Trend Analysis")

    results = latest_trends.get('results', {})

    col1, col2 = st.columns(2)

    with col1:
        if 'trending_themes' in results:
            st.subheader("📈 Trending Themes")
            for theme in results['trending_themes'][:10]:
                if isinstance(theme, dict):
                    st.success(f"**{theme.get('theme', 'N/A')}** ({theme.get('frequency', 'unknown')} frequency)")
                    st.markdown(f"_{theme.get('description', '')}_")
                else:
                    st.markdown(f"- {theme}")

    with col2:
        if 'emerging_trends' in results:
            st.subheader("🚀 Emerging Trends")
            for trend in results['emerging_trends'][:10]:
                st.info(f"- {trend}")

    if 'theme_gaps' in results:
        st.subheader("🎯 Theme Gaps & Opportunities")
        gaps = results['theme_gaps']

        for gap in gaps[:10]:
            if isinstance(gap, dict):
                with st.expander(f"**{gap.get('theme', 'N/A')}** - Demand: {gap.get('demand_estimate', 'unknown')}"):
                    st.markdown(gap.get('opportunity', ''))
            else:
                st.markdown(f"- {gap}")

    if 'recommendations' in results:
        st.subheader("💡 Product Recommendations")
        for rec in results['recommendations'][:10]:
            st.markdown(f"- {rec}")

else:
    st.info("💡 Run AI Analysis from the main dashboard to see trend insights")

st.markdown("---")

# Product browser
st.header("🔍 Product Browser")

# Filters
col1, col2, col3 = st.columns(3)

with col1:
    selected_competitors = st.multiselect(
        "Competitor",
        options=df['competitor'].unique(),
        default=list(df['competitor'].unique())[:3]  # Default to first 3
    )

with col2:
    # Get all unique themes for filter
    all_unique_themes = list(set(all_themes))
    selected_theme = st.selectbox(
        "Filter by Theme",
        options=['All'] + sorted(all_unique_themes)
    )

with col3:
    if 'price' in df.columns:
        has_price = st.checkbox("Only products with pricing", value=False)

# Apply filters
filtered_df = df[df['competitor'].isin(selected_competitors)].copy()

if selected_theme != 'All':
    filtered_df = filtered_df[filtered_df['themes'].apply(
        lambda x: selected_theme in x if isinstance(x, list) else False
    )]

if has_price and 'price' in df.columns:
    filtered_df = filtered_df[filtered_df['price'].notna()]

# Display products
st.write(f"**Showing {len(filtered_df)} products**")

# Prepare display columns
display_cols = ['competitor', 'title']
if 'price' in filtered_df.columns:
    display_cols.append('price')
if 'scraped_date' in filtered_df.columns:
    display_cols.append('scraped_date')

display_df = filtered_df[display_cols].copy()

# Add theme column
display_df['themes_str'] = filtered_df['themes'].apply(
    lambda x: ', '.join(x[:3]) if isinstance(x, list) and x else 'None'
)

st.dataframe(display_df, use_container_width=True, hide_index=True)

# Download button
st.download_button(
    label="📥 Download Product Data (CSV)",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name=f"product_data_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
    mime="text/csv"
)
