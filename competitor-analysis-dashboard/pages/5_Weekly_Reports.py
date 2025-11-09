"""
Weekly Reports Page
Generate and view comprehensive weekly market analysis reports
"""

import streamlit as st
import sys
from pathlib import Path
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from data_manager import DataManager
from ai_analyzer import MarketAnalyzer
import yaml

st.set_page_config(page_title="Weekly Reports", page_icon="📅", layout="wide")

st.title("📅 Weekly Reports")
st.markdown("Generate comprehensive weekly market analysis reports with prioritized recommendations")
st.markdown("---")

# Initialize
data_manager = DataManager()

# Load config
config_path = Path(__file__).parent.parent / 'config' / 'config.yaml'
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Sidebar controls
with st.sidebar:
    st.header("📊 Report Generation")

    if st.button("🔄 Generate New Weekly Report", type="primary"):
        st.session_state.generate_report = True

    st.markdown("---")
    st.info("""
    **Weekly Report Includes:**
    - Executive Summary
    - Top 5 Market Gaps
    - Top 5 Product Ideas
    - Pricing Recommendations
    - Marketing Priorities
    - Action Items
    """)

# Generate new report
if st.session_state.get('generate_report', False):
    st.header("🔄 Generating Weekly Report...")

    # Get recent data
    recent_data = data_manager.get_competitor_data(days_back=7)

    if not recent_data:
        st.error("❌ No recent competitor data found. Please scrape competitors first.")
        st.session_state.generate_report = False
        st.stop()

    # Prepare competitor dict
    competitor_dict = {}
    for entry in recent_data:
        name = entry.get('competitor', 'Unknown')
        if name not in competitor_dict:
            competitor_dict[name] = entry.get('data', {})

    # Initialize analyzer
    try:
        analyzer = MarketAnalyzer(model=config['ai_analysis']['model'])

        with st.spinner("🤖 Analyzing data and generating comprehensive report..."):
            store_niche = config['store']['niche']
            report = analyzer.generate_weekly_report(competitor_dict, store_niche)

            # Save report
            data_manager.save_report(report.get('report', {}))

            st.success("✅ Weekly report generated successfully!")
            st.balloons()

        st.session_state.generate_report = False
        st.rerun()

    except ValueError as e:
        st.error(f"⚠️ Error: {e}")
        st.info("Please set ANTHROPIC_API_KEY in your .env file")
        st.session_state.generate_report = False
        st.stop()

# Display reports
st.header("📚 Report History")

all_reports = data_manager.get_all_reports()

if not all_reports:
    st.info("📋 No reports generated yet. Click 'Generate New Weekly Report' to create your first report!")
    st.stop()

# Report selector
report_dates = [r.get('report_date', 'Unknown') for r in all_reports]
selected_idx = st.selectbox(
    "Select Report",
    range(len(all_reports)),
    format_func=lambda i: f"Report from {all_reports[i].get('report_date', 'Unknown')[:10]}"
)

selected_report = all_reports[selected_idx]
report_content = selected_report.get('content', {})

st.markdown("---")

# Display report content
if not report_content:
    st.warning("Report content is empty")
    st.stop()

# Executive Summary
if 'executive_summary' in report_content:
    st.header("📋 Executive Summary")
    st.info(report_content['executive_summary'])

st.markdown("---")

# Top 5 Market Gaps
if 'top_market_gaps' in report_content and report_content['top_market_gaps']:
    st.header("🎯 Top 5 Market Gaps")

    gaps = report_content['top_market_gaps'][:5]

    for idx, gap in enumerate(gaps, 1):
        if isinstance(gap, dict):
            gap_name = gap.get('gap', 'Unnamed Gap')
            opportunity = gap.get('opportunity', 'N/A')
            priority = gap.get('priority', 'unknown')
            demand = gap.get('estimated_demand', 'unknown')

            # Priority color
            priority_color = "🔴" if priority == "high" else "🟡" if priority == "medium" else "🟢"
            demand_color = "🔥" if demand == "high" else "⚡" if demand == "medium" else "💫"

            with st.expander(f"**{idx}. {gap_name}** {priority_color} {demand_color}", expanded=idx <= 2):
                st.markdown(f"**Opportunity:** {opportunity}")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Priority", priority.upper())
                with col2:
                    st.metric("Demand Estimate", demand.upper())
        else:
            st.markdown(f"{idx}. {gap}")

st.markdown("---")

# Top 5 Product Ideas
if 'top_product_ideas' in report_content and report_content['top_product_ideas']:
    st.header("💡 Top 5 Product Ideas")

    products = report_content['top_product_ideas'][:5]

    col1, col2 = st.columns(2)

    for idx, product in enumerate(products, 1):
        with (col1 if idx % 2 == 1 else col2):
            if isinstance(product, dict):
                product_name = product.get('product', 'Unnamed Product')
                theme = product.get('theme', 'N/A')
                description = product.get('description', 'N/A')
                target_price = product.get('target_price', 'N/A')

                with st.container():
                    st.subheader(f"{idx}. {product_name}")
                    st.markdown(f"**Theme:** {theme}")
                    st.markdown(f"**Description:** {description}")
                    if target_price != 'N/A':
                        st.success(f"**Suggested Price:** ${target_price}")
                    st.markdown("---")
            else:
                st.markdown(f"{idx}. {product}")
                st.markdown("---")

st.markdown("---")

# Pricing Recommendation
if 'pricing_recommendation' in report_content:
    st.header("💰 Pricing Recommendation")

    pricing = report_content['pricing_recommendation']

    if isinstance(pricing, dict):
        strategy = pricing.get('strategy', 'N/A')
        suggested_prices = pricing.get('suggested_prices', [])

        st.success(f"**Recommended Strategy:** {strategy}")

        if suggested_prices:
            st.markdown("**Suggested Price Points:**")
            for price in suggested_prices:
                if isinstance(price, dict):
                    st.markdown(f"- **${price.get('price', 'N/A')}**: {price.get('reason', '')}")
                else:
                    st.markdown(f"- {price}")
    else:
        st.markdown(pricing)

st.markdown("---")

# Marketing Priority
if 'marketing_priority' in report_content:
    st.header("📢 This Week's Marketing Priority")

    marketing = report_content['marketing_priority']

    if isinstance(marketing, dict):
        tactic = marketing.get('tactic', 'N/A')
        implementation = marketing.get('implementation', 'N/A')

        st.warning(f"**Focus Tactic:** {tactic}")
        st.info(f"**How to Implement:** {implementation}")
    else:
        st.markdown(marketing)

st.markdown("---")

# Action Items
if 'action_items' in report_content and report_content['action_items']:
    st.header("✅ Action Items")
    st.markdown("**Prioritized next steps for this week:**")

    actions = report_content['action_items']

    # Sort by priority if available
    if actions and isinstance(actions[0], dict):
        actions_sorted = sorted(actions, key=lambda x: x.get('priority', 999))
    else:
        actions_sorted = actions

    for action in actions_sorted[:10]:
        if isinstance(action, dict):
            action_text = action.get('action', 'N/A')
            priority = action.get('priority', 'N/A')
            effort = action.get('effort', 'unknown')
            impact = action.get('impact', 'unknown')

            # Create priority badge
            priority_badge = "🔴" if priority == 1 else "🟡" if priority <= 3 else "🟢"

            # Effort and impact indicators
            effort_text = f"Effort: {effort.upper()}" if effort != 'unknown' else ""
            impact_text = f"Impact: {impact.upper()}" if impact != 'unknown' else ""

            with st.expander(f"{priority_badge} Priority {priority}: {action_text}"):
                col1, col2 = st.columns(2)
                if effort_text:
                    with col1:
                        st.caption(effort_text)
                if impact_text:
                    with col2:
                        st.caption(impact_text)
        else:
            st.checkbox(action, value=False)

st.markdown("---")

# Export Options
st.header("📥 Export Report")

col1, col2, col3 = st.columns(3)

with col1:
    # Export as JSON
    import json
    st.download_button(
        label="📊 Download JSON",
        data=json.dumps(report_content, indent=2),
        file_name=f"weekly_report_{selected_report.get('report_date', '')[:10]}.json",
        mime="application/json"
    )

with col2:
    # Export as text summary
    summary_text = f"""
WEEKLY COMPETITOR ANALYSIS REPORT
Date: {selected_report.get('report_date', 'Unknown')}

EXECUTIVE SUMMARY
{report_content.get('executive_summary', 'N/A')}

TOP 5 MARKET GAPS
{chr(10).join([f"{i}. {gap.get('gap', str(gap)) if isinstance(gap, dict) else gap}" for i, gap in enumerate(report_content.get('top_market_gaps', [])[:5], 1)])}

TOP 5 PRODUCT IDEAS
{chr(10).join([f"{i}. {p.get('product', str(p)) if isinstance(p, dict) else p}" for i, p in enumerate(report_content.get('top_product_ideas', [])[:5], 1)])}

PRICING RECOMMENDATION
{report_content.get('pricing_recommendation', {}).get('strategy', 'N/A') if isinstance(report_content.get('pricing_recommendation'), dict) else report_content.get('pricing_recommendation', 'N/A')}

MARKETING PRIORITY
{report_content.get('marketing_priority', {}).get('tactic', 'N/A') if isinstance(report_content.get('marketing_priority'), dict) else report_content.get('marketing_priority', 'N/A')}

ACTION ITEMS
{chr(10).join([f"{i}. {a.get('action', str(a)) if isinstance(a, dict) else a}" for i, a in enumerate(report_content.get('action_items', [])[:10], 1)])}
    """

    st.download_button(
        label="📄 Download TXT",
        data=summary_text,
        file_name=f"weekly_report_{selected_report.get('report_date', '')[:10]}.txt",
        mime="text/plain"
    )

with col3:
    # Check if markdown file exists
    report_date = selected_report.get('report_date', '')[:10].replace('-', '')
    md_path = Path(__file__).parent.parent / 'data' / 'reports' / f'weekly_report_{report_date}.md'

    if md_path.exists():
        with open(md_path, 'r') as f:
            md_content = f.read()

        st.download_button(
            label="📝 Download MD",
            data=md_content,
            file_name=f"weekly_report_{report_date}.md",
            mime="text/markdown"
        )

st.markdown("---")
st.caption("💡 **Tip:** Generate a new report weekly to track market changes and adjust your strategy!")
