"""
Visualizations Module
Creates interactive charts and visualizations for the dashboard
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Any
import pandas as pd


class DashboardVisualizations:
    """Creates visualizations for competitor analysis dashboard"""

    @staticmethod
    def create_price_comparison(df: pd.DataFrame) -> go.Figure:
        """
        Create price comparison chart across competitors

        Args:
            df: DataFrame with columns: competitor, price, title

        Returns:
            Plotly figure
        """
        if df.empty or 'price' not in df.columns:
            return go.Figure().add_annotation(
                text="No pricing data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )

        # Remove null prices
        df_clean = df[df['price'].notna()].copy()

        if df_clean.empty:
            return go.Figure().add_annotation(
                text="No valid pricing data",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )

        fig = px.box(df_clean, x='competitor', y='price',
                     title='Price Distribution by Competitor',
                     color='competitor')

        fig.update_layout(
            xaxis_title="Competitor",
            yaxis_title="Price ($)",
            showlegend=False,
            height=500
        )

        return fig

    @staticmethod
    def create_price_histogram(df: pd.DataFrame) -> go.Figure:
        """Create histogram of all product prices"""
        if df.empty or 'price' not in df.columns:
            return go.Figure()

        df_clean = df[df['price'].notna()].copy()

        fig = px.histogram(df_clean, x='price', nbins=30,
                          title='Price Distribution Across All Competitors',
                          color='competitor')

        fig.update_layout(
            xaxis_title="Price ($)",
            yaxis_title="Number of Products",
            height=400
        )

        return fig

    @staticmethod
    def create_theme_frequency(themes_data: List[Dict[str, Any]]) -> go.Figure:
        """
        Create bar chart of theme frequencies

        Args:
            themes_data: List of dicts with 'theme' and 'count' keys

        Returns:
            Plotly figure
        """
        if not themes_data:
            return go.Figure().add_annotation(
                text="No theme data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False
            )

        df = pd.DataFrame(themes_data)

        fig = px.bar(df, x='theme', y='count',
                    title='Most Common Themes Across Competitors',
                    color='count',
                    color_continuous_scale='Viridis')

        fig.update_layout(
            xaxis_title="Theme",
            yaxis_title="Frequency",
            xaxis_tickangle=-45,
            height=500
        )

        return fig

    @staticmethod
    def create_competitor_product_count(competitor_data: Dict[str, Any]) -> go.Figure:
        """Create bar chart of product counts per competitor"""
        counts = []
        names = []

        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                names.append(name)
                counts.append(len(data.get('products', [])))

        if not names:
            return go.Figure()

        fig = go.Figure(data=[
            go.Bar(x=names, y=counts, marker_color='lightblue')
        ])

        fig.update_layout(
            title='Products Scraped per Competitor',
            xaxis_title='Competitor',
            yaxis_title='Product Count',
            height=400
        )

        return fig

    @staticmethod
    def create_price_trend_timeline(df: pd.DataFrame) -> go.Figure:
        """
        Create timeline showing price trends

        Args:
            df: DataFrame with scraped_date, competitor, price columns

        Returns:
            Plotly figure
        """
        if df.empty or 'scraped_date' not in df.columns:
            return go.Figure()

        df_clean = df[df['price'].notna()].copy()

        if df_clean.empty:
            return go.Figure()

        # Convert date strings to datetime
        df_clean['date'] = pd.to_datetime(df_clean['scraped_date'])

        # Group by date and competitor, calculate average price
        avg_prices = df_clean.groupby(['date', 'competitor'])['price'].mean().reset_index()

        fig = px.line(avg_prices, x='date', y='price', color='competitor',
                     title='Average Price Trends Over Time')

        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Average Price ($)',
            height=500
        )

        return fig

    @staticmethod
    def create_opportunity_priority_chart(opportunities: List[Dict[str, Any]]) -> go.Figure:
        """
        Create bubble chart for opportunities (priority vs demand vs effort)

        Args:
            opportunities: List of opportunity dicts

        Returns:
            Plotly figure
        """
        if not opportunities:
            return go.Figure()

        # Convert priority/demand/effort to numeric
        priority_map = {'high': 3, 'medium': 2, 'low': 1}
        demand_map = {'high': 3, 'medium': 2, 'low': 1}

        data = []
        for opp in opportunities:
            data.append({
                'opportunity': opp.get('gap', opp.get('product', 'Unknown'))[:50],
                'priority': priority_map.get(opp.get('priority', 'low'), 1),
                'demand': demand_map.get(opp.get('estimated_demand', 'low'), 1),
                'description': opp.get('opportunity', opp.get('description', ''))
            })

        df = pd.DataFrame(data)

        fig = px.scatter(df, x='priority', y='demand',
                        size=[100] * len(df),
                        hover_data=['opportunity', 'description'],
                        title='Market Opportunities: Priority vs Demand',
                        labels={'priority': 'Priority', 'demand': 'Estimated Demand'})

        fig.update_layout(
            xaxis=dict(tickmode='array', tickvals=[1, 2, 3],
                      ticktext=['Low', 'Medium', 'High']),
            yaxis=dict(tickmode='array', tickvals=[1, 2, 3],
                      ticktext=['Low', 'Medium', 'High']),
            height=500
        )

        return fig

    @staticmethod
    def create_marketing_tactics_comparison(marketing_data: Dict[str, Any]) -> go.Figure:
        """Create comparison of marketing tactics used by competitors"""
        if not marketing_data:
            return go.Figure()

        tactics_by_competitor = {}

        for competitor, data in marketing_data.items():
            marketing = data.get('marketing', {})
            tactics_by_competitor[competitor] = {
                'Banners': len(marketing.get('homepage_banners', [])),
                'Promotions': len(marketing.get('promotions', [])),
                'Messages': len(marketing.get('messaging', []))
            }

        df = pd.DataFrame(tactics_by_competitor).T.reset_index()
        df.columns = ['Competitor', 'Banners', 'Promotions', 'Messages']

        fig = px.bar(df, x='Competitor', y=['Banners', 'Promotions', 'Messages'],
                    title='Marketing Tactics by Competitor',
                    barmode='group')

        fig.update_layout(
            xaxis_title='Competitor',
            yaxis_title='Count',
            height=500
        )

        return fig

    @staticmethod
    def create_theme_category_breakdown(df: pd.DataFrame) -> go.Figure:
        """
        Create pie chart of theme categories (programming, gaming, culture, etc.)

        Args:
            df: DataFrame with themes column

        Returns:
            Plotly figure
        """
        if df.empty or 'themes' not in df.columns:
            return go.Figure()

        # Extract theme categories
        categories = []
        for themes_list in df['themes']:
            if isinstance(themes_list, list):
                for theme in themes_list:
                    if ':' in theme:
                        category = theme.split(':')[0]
                        categories.append(category)

        if not categories:
            return go.Figure()

        # Count categories
        from collections import Counter
        category_counts = Counter(categories)

        fig = go.Figure(data=[go.Pie(
            labels=list(category_counts.keys()),
            values=list(category_counts.values()),
            hole=0.3
        )])

        fig.update_layout(
            title='Theme Categories Distribution',
            height=500
        )

        return fig

    @staticmethod
    def create_metrics_cards(competitor_data: Dict[str, Any],
                           analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create summary metrics for dashboard cards

        Returns:
            Dictionary of metrics
        """
        total_products = 0
        total_competitors = 0
        avg_price = 0
        price_range = {'min': float('inf'), 'max': 0}
        unique_themes = set()

        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                total_competitors += 1
                products = data.get('products', [])
                total_products += len(products)

                for product in products:
                    price = product.get('price')
                    if price:
                        price_range['min'] = min(price_range['min'], price)
                        price_range['max'] = max(price_range['max'], price)

                    themes = product.get('themes', [])
                    unique_themes.update(themes)

        # Calculate average price from analysis
        prices = []
        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                for product in data.get('products', []):
                    if product.get('price'):
                        prices.append(product['price'])

        avg_price = sum(prices) / len(prices) if prices else 0

        # Get market gaps count
        gaps_count = 0
        if analysis_data and 'results' in analysis_data:
            results = analysis_data['results']
            if 'market_gaps' in results:
                gaps_count = len(results['market_gaps'])

        return {
            'total_products': total_products,
            'total_competitors': total_competitors,
            'avg_price': round(avg_price, 2),
            'price_range': {
                'min': round(price_range['min'], 2) if price_range['min'] != float('inf') else 0,
                'max': round(price_range['max'], 2)
            },
            'unique_themes': len(unique_themes),
            'market_gaps_identified': gaps_count
        }
