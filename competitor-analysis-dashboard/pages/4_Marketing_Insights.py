"""
Marketing Insights Page
Analyze competitor marketing strategies and get recommendations
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from collections import Counter

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_manager import DataManager
from visualizations import DashboardVisualizations

st.set_page_config(page_title="Marketing Insights", page_icon="📢", layout="wide")

st.title("📢 Marketing Insights")
st.markdown("Analyze competitor marketing strategies and discover differentiation opportunities")
st.markdown("---")

# Initialize
data_manager = DataManager()
viz = DashboardVisualizations()

# Get data
days_back = st.sidebar.slider("Days to analyze", 1, 90, 30)
competitor_data_entries = data_manager.get_competitor_data(days_back=days_back)
latest_marketing = data_manager.get_latest_analysis('marketing_strategies')

if not competitor_data_entries:
    st.info("📢 No competitor data available. Start by scraping competitors from the main dashboard.")
    st.stop()

# Prepare competitor dict
competitor_dict = {}
for entry in competitor_data_entries:
    name = entry.get('competitor', 'Unknown')
    if name not in competitor_dict:
        competitor_dict[name] = entry.get('data', {})

# Overview metrics
st.header("📊 Marketing Overview")

total_banners = 0
total_promotions = 0
total_messages = 0
competitors_with_marketing = 0

for name, data in competitor_dict.items():
    if data.get('status') == 'success':
        marketing = data.get('marketing', {})
        if marketing:
            competitors_with_marketing += 1
            total_banners += len(marketing.get('homepage_banners', []))
            total_promotions += len(set(marketing.get('promotions', [])))
            total_messages += len(marketing.get('messaging', []))

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Competitors Analyzed", competitors_with_marketing)

with col2:
    st.metric("Homepage Banners", total_banners)

with col3:
    st.metric("Promotion Types", total_promotions)

with col4:
    st.metric("Marketing Messages", total_messages)

st.markdown("---")

# Marketing tactics comparison
st.header("🔄 Marketing Tactics Comparison")

fig = viz.create_marketing_tactics_comparison(competitor_dict)
st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Competitor-by-competitor breakdown
st.header("🔍 Competitor Marketing Breakdown")

for name, data in competitor_dict.items():
    if data.get('status') == 'success':
        marketing = data.get('marketing', {})

        if marketing:
            with st.expander(f"**{name}** - {data.get('url', '')}"):
                tab1, tab2, tab3 = st.tabs(["🎯 Banners", "🎁 Promotions", "💬 Messaging"])

                with tab1:
                    banners = marketing.get('homepage_banners', [])
                    if banners:
                        st.markdown("**Homepage Banners & Hero Messages:**")
                        for idx, banner in enumerate(banners, 1):
                            st.info(f"{idx}. {banner}")
                    else:
                        st.caption("No banners captured")

                with tab2:
                    promotions = marketing.get('promotions', [])
                    if promotions:
                        st.markdown("**Active Promotion Keywords:**")
                        # Count promotion keywords
                        promo_counter = Counter(promotions)
                        promo_df = pd.DataFrame(promo_counter.most_common(),
                                               columns=['Promotion Type', 'Frequency'])
                        st.dataframe(promo_df, hide_index=True)
                    else:
                        st.caption("No promotions detected")

                with tab3:
                    messages = marketing.get('messaging', [])
                    if messages:
                        st.markdown("**Brand Messaging:**")
                        for msg in messages:
                            st.success(f"_{msg}_")
                    else:
                        st.caption("No messaging captured")

st.markdown("---")

# AI Marketing Analysis
if latest_marketing:
    st.header("🤖 AI Marketing Analysis")

    results = latest_marketing.get('results', {})

    # Common tactics
    if 'common_tactics' in results and results['common_tactics']:
        st.subheader("📋 Common Marketing Tactics")
        st.markdown("**Most competitors are using these approaches:**")

        tactics = results['common_tactics']
        for idx, tactic in enumerate(tactics, 1):
            st.markdown(f"{idx}. {tactic}")

    st.markdown("---")

    # Unique approaches
    if 'unique_approaches' in results and results['unique_approaches']:
        st.subheader("✨ Unique Competitor Approaches")

        unique = results['unique_approaches']

        if isinstance(unique, dict):
            for competitor, approach in unique.items():
                st.success(f"**{competitor}:** {approach}")
        else:
            for approach in unique:
                st.markdown(f"- {approach}")

    st.markdown("---")

    # Messaging themes
    if 'messaging_themes' in results and results['messaging_themes']:
        st.subheader("💬 Key Messaging Themes")

        col1, col2 = st.columns(2)

        themes = results['messaging_themes']
        mid = len(themes) // 2

        with col1:
            for theme in themes[:mid]:
                st.info(f"• {theme}")

        with col2:
            for theme in themes[mid:]:
                st.info(f"• {theme}")

    st.markdown("---")

    # Marketing gaps
    if 'marketing_gaps' in results and results['marketing_gaps']:
        st.subheader("🎯 Marketing Gaps & Opportunities")
        st.markdown("**Underutilized strategies that could give you an edge:**")

        gaps = results['marketing_gaps']
        for idx, gap in enumerate(gaps, 1):
            st.warning(f"{idx}. {gap}")

    st.markdown("---")

    # Recommendations
    if 'recommendations' in results and results['recommendations']:
        st.subheader("💡 Marketing Strategy Recommendations")

        recs = results['recommendations']

        for idx, rec in enumerate(recs, 1):
            if isinstance(rec, dict):
                strategy = rec.get('strategy', 'Unnamed Strategy')
                rationale = rec.get('rationale', 'N/A')
                implementation = rec.get('implementation', 'N/A')

                with st.expander(f"**{idx}. {strategy}**", expanded=idx <= 3):
                    st.markdown(f"**Why this works:** {rationale}")
                    st.success(f"**How to implement:** {implementation}")
            else:
                st.markdown(f"{idx}. {rec}")

else:
    st.info("💡 Run AI Analysis from the main dashboard to get marketing insights")

st.markdown("---")

# Promotion Analysis
st.header("🎁 Promotion Strategy Analysis")

all_promotions = []
promotion_by_competitor = {}

for name, data in competitor_dict.items():
    if data.get('status') == 'success':
        marketing = data.get('marketing', {})
        promotions = marketing.get('promotions', [])
        all_promotions.extend(promotions)
        promotion_by_competitor[name] = promotions

# Count promotion types
if all_promotions:
    promo_counter = Counter(all_promotions)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Most Common Promotions")
        top_promos = promo_counter.most_common(10)
        promo_df = pd.DataFrame(top_promos, columns=['Promotion Type', 'Frequency'])

        import plotly.express as px
        fig = px.bar(promo_df, x='Promotion Type', y='Frequency',
                    title='Top Promotion Keywords Across Competitors')
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Promotion Distribution")

        # Create a matrix of promotions by competitor
        promo_types = list(promo_counter.keys())[:10]  # Top 10
        matrix_data = []

        for competitor, promos in promotion_by_competitor.items():
            row = {'Competitor': competitor}
            for promo_type in promo_types:
                row[promo_type] = promos.count(promo_type)
            matrix_data.append(row)

        if matrix_data:
            matrix_df = pd.DataFrame(matrix_data)
            st.dataframe(matrix_df, hide_index=True)
else:
    st.info("No promotion data found")

st.markdown("---")

# Messaging Analysis
st.header("💬 Brand Messaging Analysis")

all_messages = []
for name, data in competitor_dict.items():
    if data.get('status') == 'success':
        marketing = data.get('marketing', {})
        messages = marketing.get('messaging', [])
        for msg in messages:
            all_messages.append({
                'competitor': name,
                'message': msg
            })

if all_messages:
    msg_df = pd.DataFrame(all_messages)

    st.subheader("All Captured Brand Messages")
    for idx, row in msg_df.iterrows():
        st.markdown(f"**{row['competitor']}:** _{row['message']}_")

    # Download messages
    st.download_button(
        label="📥 Download All Messages (CSV)",
        data=msg_df.to_csv(index=False).encode('utf-8'),
        file_name=f"competitor_messaging_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
else:
    st.info("No brand messaging captured yet")

st.markdown("---")

# Action plan
st.header("📋 Your Marketing Action Plan")

st.markdown("""
Based on the analysis above, here's how to apply these insights:

### 1. **Identify Your Unique Angle**
- Review the common tactics and find gaps
- Look at what competitors are NOT doing
- Align your messaging with authentic geek culture

### 2. **Prioritize High-Impact Tactics**
- Focus on underutilized strategies
- Implement tactics with low effort but high impact
- Test different messaging themes

### 3. **Monitor and Adapt**
- Regularly scrape competitors to track changes
- Run AI analysis monthly to spot new trends
- Adjust your strategy based on what's working

### 4. **Stay Authentic**
- Geek culture values authenticity
- Use inside jokes and references your audience will appreciate
- Don't just copy competitors - differentiate!
""")

# Export button
st.markdown("---")
if latest_marketing:
    import json
    st.download_button(
        label="📊 Download Marketing Analysis (JSON)",
        data=json.dumps(latest_marketing.get('results', {}), indent=2),
        file_name=f"marketing_analysis_{pd.Timestamp.now().strftime('%Y%m%d')}.json",
        mime="application/json"
    )
