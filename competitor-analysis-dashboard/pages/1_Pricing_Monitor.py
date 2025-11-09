"""
Pricing Monitor Page
Track and analyze competitor pricing strategies
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_manager import DataManager
from visualizations import DashboardVisualizations

st.set_page_config(page_title="Pricing Monitor", page_icon="💰", layout="wide")

st.title("💰 Pricing Monitor")
st.markdown("Track competitor pricing and identify optimal price points")
st.markdown("---")

# Initialize data manager
data_manager = DataManager()
viz = DashboardVisualizations()

# Settings
days_back = st.sidebar.slider("Days of data to analyze", 1, 90, 30)

# Get data
df = data_manager.get_competitor_dataframe(days_back=days_back)
latest_pricing_analysis = data_manager.get_latest_analysis('pricing_strategy')

if df.empty:
    st.info("📊 No pricing data available yet. Scrape competitor data from the main dashboard.")
    st.stop()

# Filter out rows without prices
df_with_prices = df[df['price'].notna()].copy()

if df_with_prices.empty:
    st.warning("No pricing information found in the collected data.")
    st.stop()

# Summary metrics
st.header("📊 Pricing Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_price = df_with_prices['price'].mean()
    st.metric("Average Price", f"${avg_price:.2f}")

with col2:
    median_price = df_with_prices['price'].median()
    st.metric("Median Price", f"${median_price:.2f}")

with col3:
    min_price = df_with_prices['price'].min()
    st.metric("Lowest Price", f"${min_price:.2f}")

with col4:
    max_price = df_with_prices['price'].max()
    st.metric("Highest Price", f"${max_price:.2f}")

st.markdown("---")

# Visualizations
col1, col2 = st.columns(2)

with col1:
    st.subheader("Price Distribution by Competitor")
    fig1 = viz.create_price_comparison(df_with_prices)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("Overall Price Distribution")
    fig2 = viz.create_price_histogram(df_with_prices)
    st.plotly_chart(fig2, use_container_width=True)

# Price trends over time
if 'scraped_date' in df_with_prices.columns:
    st.subheader("Price Trends Over Time")
    fig3 = viz.create_price_trend_timeline(df_with_prices)
    st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

# AI Analysis insights
if latest_pricing_analysis:
    st.header("🤖 AI Pricing Insights")

    results = latest_pricing_analysis.get('results', {})

    if 'pricing_segments' in results:
        st.subheader("Pricing Segments")

        segments = results['pricing_segments']

        col1, col2, col3 = st.columns(3)

        with col1:
            budget = segments.get('budget', {})
            if budget.get('range'):
                st.info(f"""
                **Budget Segment**
                - Range: ${budget['range'][0]:.2f} - ${budget['range'][1]:.2f}
                - Competitors: {', '.join(budget.get('competitors', [])[:3])}
                """)

        with col2:
            mid = segments.get('mid_range', {})
            if mid.get('range'):
                st.success(f"""
                **Mid-Range Segment**
                - Range: ${mid['range'][0]:.2f} - ${mid['range'][1]:.2f}
                - Competitors: {', '.join(mid.get('competitors', [])[:3])}
                """)

        with col3:
            premium = segments.get('premium', {})
            if premium.get('range'):
                st.warning(f"""
                **Premium Segment**
                - Range: ${premium['range'][0]:.2f} - ${premium['range'][1]:.2f}
                - Competitors: {', '.join(premium.get('competitors', [])[:3])}
                """)

    if 'recommended_strategy' in results:
        st.subheader("💡 Recommended Pricing Strategy")
        st.success(results['recommended_strategy'])

    if 'suggested_price_points' in results:
        st.subheader("🎯 Suggested Price Points")
        for suggestion in results['suggested_price_points']:
            if isinstance(suggestion, dict):
                price = suggestion.get('price', 'N/A')
                rationale = suggestion.get('rationale', '')
                st.markdown(f"- **${price}**: {rationale}")
            else:
                st.markdown(f"- {suggestion}")

    if 'pricing_gaps' in results:
        st.subheader("🔍 Pricing Gaps & Opportunities")
        for gap in results['pricing_gaps']:
            st.markdown(f"- {gap}")

else:
    st.info("💡 Run AI Analysis from the main dashboard to see pricing insights")

st.markdown("---")

# Detailed price table
st.header("📋 Detailed Pricing Data")

# Add filters
col1, col2 = st.columns(2)

with col1:
    selected_competitors = st.multiselect(
        "Filter by Competitor",
        options=df_with_prices['competitor'].unique(),
        default=df_with_prices['competitor'].unique()
    )

with col2:
    price_range = st.slider(
        "Price Range",
        float(df_with_prices['price'].min()),
        float(df_with_prices['price'].max()),
        (float(df_with_prices['price'].min()), float(df_with_prices['price'].max()))
    )

# Apply filters
filtered_df = df_with_prices[
    (df_with_prices['competitor'].isin(selected_competitors)) &
    (df_with_prices['price'] >= price_range[0]) &
    (df_with_prices['price'] <= price_range[1])
]

# Display table
display_columns = ['competitor', 'title', 'price', 'scraped_date']
available_columns = [col for col in display_columns if col in filtered_df.columns]

st.dataframe(
    filtered_df[available_columns].sort_values('price', ascending=True),
    use_container_width=True,
    hide_index=True
)

# Download data
st.download_button(
    label="📥 Download Pricing Data (CSV)",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name=f"pricing_data_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
    mime="text/csv"
)

# Competitor comparison
st.markdown("---")
st.header("🔄 Competitor Comparison")

competitor_stats = df_with_prices.groupby('competitor').agg({
    'price': ['count', 'mean', 'min', 'max', 'std']
}).round(2)

competitor_stats.columns = ['Product Count', 'Avg Price', 'Min Price', 'Max Price', 'Price Std Dev']

st.dataframe(competitor_stats, use_container_width=True)
