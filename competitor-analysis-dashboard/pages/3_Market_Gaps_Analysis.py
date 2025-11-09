"""
Market Gaps Analysis Page
Identify underserved niches and product opportunities
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_manager import DataManager
from visualizations import DashboardVisualizations

st.set_page_config(page_title="Market Gaps Analysis", page_icon="🎯", layout="wide")

st.title("🎯 Market Gaps Analysis")
st.markdown("Discover underserved niches and product opportunities in the geek apparel market")
st.markdown("---")

# Initialize
data_manager = DataManager()
viz = DashboardVisualizations()

# Get latest analysis
latest_gaps = data_manager.get_latest_analysis('market_gaps')

if not latest_gaps:
    st.warning("⚠️ No market gap analysis available yet.")
    st.info("""
    To generate market gap analysis:
    1. Scrape competitor data from the main dashboard
    2. Run AI Analysis
    3. Come back to this page to see the insights
    """)
    st.stop()

results = latest_gaps.get('results', {})

if not results:
    st.error("Analysis results are empty. Please run the AI analysis again.")
    st.stop()

# Analysis timestamp
timestamp = latest_gaps.get('timestamp', 'Unknown')
st.caption(f"📅 Analysis generated: {timestamp}")

# Key insights overview
st.header("📊 Key Insights Overview")

col1, col2, col3 = st.columns(3)

with col1:
    gaps_count = len(results.get('market_gaps', []))
    st.metric("Market Gaps Identified", gaps_count)

with col2:
    niches_count = len(results.get('underserved_niches', []))
    st.metric("Underserved Niches", niches_count)

with col3:
    opps_count = len(results.get('product_opportunities', []))
    st.metric("Product Opportunities", opps_count)

st.markdown("---")

# Market Gaps
st.header("🔍 Identified Market Gaps")

if 'market_gaps' in results and results['market_gaps']:
    gaps = results['market_gaps']

    # Display as cards
    for idx, gap in enumerate(gaps, 1):
        with st.expander(f"**Gap #{idx}**: {gap[:100] if isinstance(gap, str) else str(gap)[:100]}...", expanded=idx <= 3):
            if isinstance(gap, dict):
                st.markdown(f"**Description:** {gap.get('description', gap.get('gap', 'N/A'))}")
                if 'opportunity' in gap:
                    st.success(f"💡 **Opportunity:** {gap['opportunity']}")
                if 'priority' in gap:
                    priority = gap['priority']
                    color = "🔴" if priority == "high" else "🟡" if priority == "medium" else "🟢"
                    st.markdown(f"{color} **Priority:** {priority.upper()}")
            else:
                st.markdown(gap)
else:
    st.info("No specific market gaps identified in this analysis.")

st.markdown("---")

# Underserved Niches
st.header("🎯 Underserved Niches")

if 'underserved_niches' in results and results['underserved_niches']:
    niches = results['underserved_niches']

    # Create tabs for better organization
    if len(niches) > 5:
        # Split into chunks
        chunk_size = 5
        niche_chunks = [niches[i:i + chunk_size] for i in range(0, len(niches), chunk_size)]

        tabs = st.tabs([f"Niches {i*chunk_size + 1}-{min((i+1)*chunk_size, len(niches))}"
                       for i in range(len(niche_chunks))])

        for tab, chunk in zip(tabs, niche_chunks):
            with tab:
                for niche in chunk:
                    if isinstance(niche, dict):
                        st.subheader(niche.get('niche', 'Unnamed Niche'))
                        st.markdown(f"**Description:** {niche.get('description', 'N/A')}")
                        if 'target_audience' in niche:
                            st.markdown(f"**Target Audience:** {niche['target_audience']}")
                        if 'potential' in niche:
                            st.success(f"**Potential:** {niche['potential']}")
                    else:
                        st.markdown(f"- {niche}")
                    st.markdown("---")
    else:
        for niche in niches:
            if isinstance(niche, dict):
                st.subheader(niche.get('niche', 'Unnamed Niche'))
                st.markdown(f"**Description:** {niche.get('description', 'N/A')}")
                if 'target_audience' in niche:
                    st.markdown(f"**Target Audience:** {niche['target_audience']}")
                if 'potential' in niche:
                    st.success(f"**Potential:** {niche['potential']}")
            else:
                st.markdown(f"- {niche}")
            st.markdown("---")
else:
    st.info("No underserved niches identified in this analysis.")

st.markdown("---")

# Product Opportunities
st.header("💡 Product Opportunities")

if 'product_opportunities' in results and results['product_opportunities']:
    opportunities = results['product_opportunities']

    # Visualize opportunities by priority and demand if available
    opportunities_for_viz = [
        opp for opp in opportunities
        if isinstance(opp, dict) and ('priority' in opp or 'demand' in opp or 'estimated_demand' in opp)
    ]

    if opportunities_for_viz:
        st.subheader("Opportunity Priority Map")
        fig = viz.create_opportunity_priority_chart(opportunities_for_viz)
        st.plotly_chart(fig, use_container_width=True)

    # Display opportunities as cards
    st.subheader("Detailed Opportunities")

    for idx, opp in enumerate(opportunities, 1):
        if isinstance(opp, dict):
            title = opp.get('product', opp.get('theme', f'Opportunity #{idx}'))
            theme = opp.get('theme', 'N/A')
            description = opp.get('description', 'N/A')
            target_price = opp.get('target_price', 'N/A')

            with st.expander(f"**{idx}. {title}**"):
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(f"**Theme:** {theme}")
                    st.markdown(f"**Description:** {description}")

                with col2:
                    if target_price != 'N/A':
                        st.metric("Suggested Price", f"${target_price}")

                    if 'priority' in opp:
                        priority = opp['priority']
                        color = "🔴" if priority == "high" else "🟡" if priority == "medium" else "🟢"
                        st.markdown(f"{color} **Priority:** {priority.upper()}")

                    if 'estimated_demand' in opp:
                        st.markdown(f"**Estimated Demand:** {opp['estimated_demand'].upper()}")

                if 'rationale' in opp:
                    st.info(f"💭 **Rationale:** {opp['rationale']}")
        else:
            st.markdown(f"{idx}. {opp}")
else:
    st.info("No specific product opportunities identified in this analysis.")

st.markdown("---")

# Trending vs Declining
col1, col2 = st.columns(2)

with col1:
    if 'trending_themes' in results and results['trending_themes']:
        st.header("📈 Trending Themes")
        trending = results['trending_themes']

        for theme in trending[:10]:
            if isinstance(theme, dict):
                st.success(f"**{theme.get('theme', 'N/A')}**")
                st.caption(theme.get('description', ''))
            else:
                st.success(f"- {theme}")

with col2:
    if 'declining_themes' in results and results.get('declining_themes'):
        st.header("📉 Declining Themes")
        declining = results['declining_themes']

        for theme in declining[:10]:
            st.warning(f"- {theme}")

st.markdown("---")

# Differentiation Strategies
if 'differentiation_strategies' in results and results['differentiation_strategies']:
    st.header("🚀 Differentiation Strategies")

    strategies = results['differentiation_strategies']

    for idx, strategy in enumerate(strategies, 1):
        if isinstance(strategy, dict):
            st.subheader(f"{idx}. {strategy.get('strategy', 'Unnamed Strategy')}")
            st.markdown(strategy.get('description', ''))
            if 'implementation' in strategy:
                st.info(f"**How to implement:** {strategy['implementation']}")
        else:
            st.markdown(f"{idx}. {strategy}")

st.markdown("---")

# Priority Recommendations
if 'priority_recommendations' in results and results['priority_recommendations']:
    st.header("⚡ Priority Recommendations")
    st.markdown("**Top actions to take immediately:**")

    recs = results['priority_recommendations']

    for idx, rec in enumerate(recs[:5], 1):
        if isinstance(rec, dict):
            action = rec.get('action', rec.get('recommendation', 'N/A'))
            priority = rec.get('priority', 1)
            impact = rec.get('impact', 'unknown')

            icon = "🔴" if priority == 1 else "🟡" if priority <= 3 else "🟢"
            st.markdown(f"{icon} **{idx}. {action}**")

            if impact != 'unknown':
                st.caption(f"Expected Impact: {impact.upper()}")
        else:
            st.markdown(f"{idx}. {rec}")

st.markdown("---")

# Action Items Download
st.header("📥 Export Analysis")

col1, col2 = st.columns(2)

with col1:
    # Create a summary text file
    summary_text = f"""
MARKET GAPS ANALYSIS SUMMARY
Generated: {timestamp}

=== MARKET GAPS ===
{chr(10).join([f"- {gap}" if isinstance(gap, str) else f"- {gap.get('description', str(gap))}" for gap in results.get('market_gaps', [])])}

=== UNDERSERVED NICHES ===
{chr(10).join([f"- {niche}" if isinstance(niche, str) else f"- {niche.get('niche', str(niche))}: {niche.get('description', '')}" for niche in results.get('underserved_niches', [])])}

=== PRODUCT OPPORTUNITIES ===
{chr(10).join([f"- {opp}" if isinstance(opp, str) else f"- {opp.get('product', str(opp))}: {opp.get('description', '')}" for opp in results.get('product_opportunities', [])])}

=== PRIORITY RECOMMENDATIONS ===
{chr(10).join([f"{i}. {rec}" if isinstance(rec, str) else f"{i}. {rec.get('action', str(rec))}" for i, rec in enumerate(results.get('priority_recommendations', []), 1)])}
    """

    st.download_button(
        label="📄 Download Summary (TXT)",
        data=summary_text,
        file_name=f"market_gaps_summary_{pd.Timestamp.now().strftime('%Y%m%d')}.txt",
        mime="text/plain"
    )

with col2:
    # Export full JSON
    import json
    st.download_button(
        label="📊 Download Full Analysis (JSON)",
        data=json.dumps(results, indent=2),
        file_name=f"market_gaps_full_{pd.Timestamp.now().strftime('%Y%m%d')}.json",
        mime="application/json"
    )

# Refresh hint
st.markdown("---")
st.info("💡 **Tip:** Run the AI analysis regularly to get updated insights as you collect more competitor data!")
