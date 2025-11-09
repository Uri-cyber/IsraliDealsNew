"""
AI Analyzer Module
Uses Claude API to analyze competitor data and identify market opportunities
"""

import anthropic
import os
import json
from typing import Dict, List, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MarketAnalyzer:
    """Analyzes competitor data using Claude AI to identify opportunities"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model

    def analyze_market_gaps(self, competitor_data: Dict[str, Any],
                           store_niche: str) -> Dict[str, Any]:
        """
        Analyze competitor data to identify market gaps and opportunities

        Args:
            competitor_data: Dictionary of competitor data
            store_niche: Description of your store's niche

        Returns:
            Analysis results with identified opportunities
        """
        logger.info("Analyzing market gaps...")

        # Prepare data summary for analysis
        data_summary = self._prepare_data_summary(competitor_data)

        prompt = f"""You are analyzing competitor data for a geek-themed apparel store: {store_niche}

Here's the competitor data:
{json.dumps(data_summary, indent=2)}

Please analyze this data and identify:

1. **Market Gaps**: What themes, programming languages, frameworks, or gaming references are underrepresented or missing entirely?

2. **Underserved Niches**: What specific developer or gamer communities aren't being served well?

3. **Product Opportunities**: Specific product ideas that would fill these gaps and align with authentic geek culture.

4. **Trend Analysis**: What themes are trending? What's becoming outdated?

5. **Differentiation Opportunities**: How can we stand out from these competitors?

Focus especially on:
- Programming languages (Python, Rust, Go, JavaScript, etc.)
- Frameworks and tools (React, Docker, Kubernetes, etc.)
- Gaming culture (retro gaming, esports, specific game franchises)
- Developer humor and inside jokes
- Open source culture

Provide actionable, specific recommendations that can be implemented immediately.

Format your response as JSON with these sections:
{{
  "market_gaps": [list of identified gaps],
  "underserved_niches": [list of niches with descriptions],
  "product_opportunities": [list of specific product ideas with themes],
  "trending_themes": [list of themes gaining traction],
  "differentiation_strategies": [list of ways to stand out],
  "priority_recommendations": [top 5 immediate actions to take]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text

            # Try to extract JSON from response
            analysis = self._extract_json_from_response(response_text)

            return {
                "analysis_type": "market_gaps",
                "timestamp": data_summary.get('timestamp', ''),
                "results": analysis,
                "raw_response": response_text
            }

        except Exception as e:
            logger.error(f"Error in market gap analysis: {e}")
            return {
                "error": str(e),
                "analysis_type": "market_gaps"
            }

    def analyze_pricing_strategy(self, competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze competitor pricing strategies and recommend optimal pricing

        Args:
            competitor_data: Dictionary of competitor data

        Returns:
            Pricing analysis and recommendations
        """
        logger.info("Analyzing pricing strategies...")

        data_summary = self._prepare_data_summary(competitor_data)

        prompt = f"""Analyze the pricing strategies of these competitors in the geek apparel market:

{json.dumps(data_summary, indent=2)}

Provide analysis on:

1. **Pricing Tiers**: How do competitors segment their pricing?
2. **Value Positioning**: Premium vs budget positioning
3. **Price Points**: Most common price points and sweet spots
4. **Pricing Gaps**: Opportunities for different pricing strategies
5. **Recommendations**: Optimal pricing strategy for a new competitor

Format response as JSON:
{{
  "pricing_segments": {{
    "budget": {{"range": [min, max], "competitors": []}},
    "mid_range": {{"range": [min, max], "competitors": []}},
    "premium": {{"range": [min, max], "competitors": []}}
  }},
  "common_price_points": [list of popular prices],
  "pricing_gaps": [opportunities for different pricing],
  "recommended_strategy": "description",
  "suggested_price_points": [list of recommended prices with rationale]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text
            analysis = self._extract_json_from_response(response_text)

            return {
                "analysis_type": "pricing_strategy",
                "results": analysis,
                "raw_response": response_text
            }

        except Exception as e:
            logger.error(f"Error in pricing analysis: {e}")
            return {"error": str(e), "analysis_type": "pricing_strategy"}

    def analyze_marketing_strategies(self, competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze competitor marketing approaches

        Args:
            competitor_data: Dictionary of competitor data

        Returns:
            Marketing analysis and recommendations
        """
        logger.info("Analyzing marketing strategies...")

        # Extract marketing info
        marketing_summary = {}
        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                marketing_summary[name] = {
                    'marketing': data.get('marketing', {}),
                    'url': data.get('url', '')
                }

        prompt = f"""Analyze the marketing strategies of these geek apparel competitors:

{json.dumps(marketing_summary, indent=2)}

Identify:

1. **Common Marketing Tactics**: What approaches do most competitors use?
2. **Unique Approaches**: What makes each competitor's marketing distinctive?
3. **Messaging Themes**: What key messages and value propositions are used?
4. **Marketing Gaps**: What marketing angles are underutilized?
5. **Recommendations**: Specific marketing strategies to differentiate and attract geek/developer audience

Format as JSON:
{{
  "common_tactics": [list of widely used tactics],
  "unique_approaches": {{"competitor": "unique tactic"}},
  "messaging_themes": [list of themes],
  "marketing_gaps": [underutilized strategies],
  "recommendations": [
    {{"strategy": "description", "rationale": "why this works", "implementation": "how to do it"}}
  ]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text
            analysis = self._extract_json_from_response(response_text)

            return {
                "analysis_type": "marketing_strategies",
                "results": analysis,
                "raw_response": response_text
            }

        except Exception as e:
            logger.error(f"Error in marketing analysis: {e}")
            return {"error": str(e), "analysis_type": "marketing_strategies"}

    def analyze_product_trends(self, competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze product trends and themes across competitors

        Args:
            competitor_data: Dictionary of competitor data

        Returns:
            Product trend analysis
        """
        logger.info("Analyzing product trends...")

        # Extract product themes
        all_themes = []
        all_products = []

        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                products = data.get('products', [])
                for product in products:
                    all_themes.extend(product.get('themes', []))
                    all_products.append({
                        'competitor': name,
                        'title': product.get('title', ''),
                        'themes': product.get('themes', [])
                    })

        prompt = f"""Analyze product trends in the geek apparel market based on these products:

Total products analyzed: {len(all_products)}
Themes found: {list(set(all_themes))}

Sample products:
{json.dumps(all_products[:30], indent=2)}

Identify:

1. **Trending Themes**: What themes/topics are most popular?
2. **Emerging Trends**: What's gaining momentum?
3. **Declining Themes**: What's becoming less common?
4. **Theme Gaps**: What popular programming/gaming themes are missing?
5. **Seasonal Patterns**: Any seasonal or timely themes?

Format as JSON:
{{
  "trending_themes": [
    {{"theme": "name", "frequency": "high/medium/low", "description": "why it's trending"}}
  ],
  "emerging_trends": [list],
  "declining_themes": [list],
  "theme_gaps": [
    {{"theme": "name", "opportunity": "why this is a gap", "demand_estimate": "high/medium/low"}}
  ],
  "recommendations": [actionable product ideas]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text
            analysis = self._extract_json_from_response(response_text)

            return {
                "analysis_type": "product_trends",
                "total_products": len(all_products),
                "unique_themes": len(set(all_themes)),
                "results": analysis,
                "raw_response": response_text
            }

        except Exception as e:
            logger.error(f"Error in product trend analysis: {e}")
            return {"error": str(e), "analysis_type": "product_trends"}

    def generate_weekly_report(self, competitor_data: Dict[str, Any],
                              store_niche: str) -> Dict[str, Any]:
        """
        Generate comprehensive weekly report with top recommendations

        Args:
            competitor_data: Dictionary of competitor data
            store_niche: Description of store niche

        Returns:
            Weekly report with prioritized recommendations
        """
        logger.info("Generating weekly report...")

        # Run all analyses
        market_gaps = self.analyze_market_gaps(competitor_data, store_niche)
        pricing = self.analyze_pricing_strategy(competitor_data)
        marketing = self.analyze_marketing_strategies(competitor_data)
        trends = self.analyze_product_trends(competitor_data)

        # Generate summary report
        prompt = f"""Based on these comprehensive analyses of the geek apparel market, create a weekly executive summary report.

Market Gaps Analysis:
{json.dumps(market_gaps.get('results', {}), indent=2)}

Pricing Strategy Analysis:
{json.dumps(pricing.get('results', {}), indent=2)}

Marketing Analysis:
{json.dumps(marketing.get('results', {}), indent=2)}

Product Trends Analysis:
{json.dumps(trends.get('results', {}), indent=2)}

Create a concise weekly report with:

1. **Executive Summary**: Key findings in 2-3 sentences
2. **Top 5 Market Gaps**: Most important opportunities with demand estimates
3. **Top 5 Product Ideas**: Specific products to develop immediately
4. **Pricing Recommendation**: Optimal pricing strategy
5. **Marketing Priority**: Top marketing tactic to implement this week
6. **Action Items**: Concrete next steps with priority order

Format as JSON:
{{
  "executive_summary": "text",
  "top_market_gaps": [
    {{"gap": "description", "opportunity": "what to do", "priority": "high/medium/low", "estimated_demand": "high/medium/low"}}
  ],
  "top_product_ideas": [
    {{"product": "name", "theme": "theme", "description": "details", "target_price": price}}
  ],
  "pricing_recommendation": {{"strategy": "text", "suggested_prices": []}},
  "marketing_priority": {{"tactic": "text", "implementation": "how to"}},
  "action_items": [
    {{"action": "what to do", "priority": 1-5, "effort": "low/medium/high", "impact": "low/medium/high"}}
  ]
}}"""

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text
            report = self._extract_json_from_response(response_text)

            return {
                "report_type": "weekly_summary",
                "generated_date": data_summary.get('timestamp', ''),
                "analyses_included": ["market_gaps", "pricing", "marketing", "product_trends"],
                "report": report,
                "full_analyses": {
                    "market_gaps": market_gaps,
                    "pricing": pricing,
                    "marketing": marketing,
                    "trends": trends
                }
            }

        except Exception as e:
            logger.error(f"Error generating weekly report: {e}")
            return {"error": str(e), "report_type": "weekly_summary"}

    def _prepare_data_summary(self, competitor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare a summary of competitor data for AI analysis"""
        from datetime import datetime

        summary = {
            "timestamp": datetime.now().isoformat(),
            "competitors": {}
        }

        for name, data in competitor_data.items():
            if data.get('status') == 'success':
                products = data.get('products', [])
                summary['competitors'][name] = {
                    "url": data.get('url', ''),
                    "product_count": len(products),
                    "pricing": data.get('pricing_strategy', {}),
                    "themes": list(set([
                        theme
                        for product in products
                        for theme in product.get('themes', [])
                    ])),
                    "sample_products": products[:10],
                    "marketing": data.get('marketing', {})
                }

        return summary

    def _extract_json_from_response(self, response_text: str) -> Any:
        """Extract JSON from AI response, handling markdown code blocks"""
        # Try to find JSON in code blocks
        import re

        # Look for JSON in markdown code blocks
        json_pattern = r'```(?:json)?\s*(\{.*?\})\s*```'
        match = re.search(json_pattern, response_text, re.DOTALL)

        if match:
            json_str = match.group(1)
        else:
            # Try to find raw JSON
            json_pattern = r'\{.*\}'
            match = re.search(json_pattern, response_text, re.DOTALL)
            if match:
                json_str = match.group(0)
            else:
                # Return the raw response if no JSON found
                return {"raw_text": response_text}

        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # If parsing fails, return raw text
            return {"raw_text": response_text}
