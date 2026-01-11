
# """
# Simplified Agent System for Feedback Analysis
# Compatible with LangChain 1.2.0
# """

# from langchain_core.tools import tool
# from langgraph.prebuilt import create_react_agent
# from langchain_core.messages import HumanMessage, SystemMessage
# from fdbk_analysis.llm_config import llm,llm1
# import json
# import re


# # ====================
# # AGENT TOOLS
# # ====================

# @tool
# def analyze_user_feedback(feedback_json: str) -> str:
#     """
#     Analyze product feedback from USER PERSPECTIVE.
    
#     Args:
#         feedback_json: JSON string with user feedback data
        
#     Returns:
#         User-centric analysis with pain points, sentiment, and urgent issues
#     """
#     prompt = f"""You are an AI content specialist creating transparent yet positive product summaries 
# for customers based on real reviews.

# Objective:
# Summarize customer sentiment in a friendly, clear, and honest way for each product.

# Include:
# - Average star rating (1–5)
# - 2–3 short review highlights (mix of positive and constructive)
# - A short one-sentence summary of overall customer sentiment (e.g., "Most users love the comfort and durability.")
# - Keep tone customer-friendly, encouraging, and trustworthy.

# Output Format:
# For each product, show:
# -------------------------------------
# Product Name: <name>
# Average Rating: <rating>
# Summary: <one-sentence sentiment>
#  Highlights:
#    - "<review 1>"
#    - "<review 2>"
#    - "<review 3>"
# -------------------------------------

# Ensure phrasing is natural, engaging, and suitable for e-commerce product listings.
# Avoid overly technical or negative language.

# Feedback Data: {feedback_json}"""

#     response = llm.invoke(prompt)
#     return response.content if hasattr(response, 'content') else str(response)


# def run_user_analysis(feedback_data: list[dict]) -> str:
#     """
#     Analyze product feedback from the user's perspective.
#     Uses plain chat model (no function calling).
#     """
#     if not feedback_data:
#         return "No feedback data available for analysis."

#     feedback_json = json.dumps(feedback_data, indent=2)

#     prompt = f"""
# You are an AI content specialist analyzing customer product reviews
# to generate friendly & clear product summaries.

# Analyze the following feedback from USER perspective:

# Feedback Data:
# {feedback_json}

# Please provide:
# - ⭐ Average rating (1–5)
# - 📌 2–3 short highlights (mix of positive and constructive points)
# - 📝 One concise summary sentence about sentiment

# Output Format (IMPORTANT — follow exactly):
# -------------------------------------
# Product Name: <name>
# Average Rating: <rating>
# Summary: <short sentiment>
# Highlights:
#  - "<review 1>"
#  - "<review 2>"
#  - "<review 3>"
# -------------------------------------
# """

#     response = llm1.invoke([HumanMessage(content=prompt)])
#     return response.content if hasattr(response, "content") else str(response)

# # ====================
# # DIRECT LLM CALL FOR MANAGEMENT ANALYSIS
# # ====================

# def run_management_analysis_direct(feedback_data: list[dict]) -> dict:
#     """
#     Direct LLM call without agent wrapper for reliable JSON output.
    
#     Args:
#         feedback_data: List of feedback dictionaries
        
#     Returns:
#         Management insights as dict
#     """
#     if not feedback_data:
#         raise ValueError("No feedback data provided")
    
#     # Extract metadata
#     # category = feedback_data[0].get('category', 'Unknown')
#     # brands = list(set(item.get('brand', 'Unknown') for item in feedback_data))
#     # # total_feedback = len(feedback_data)
#     # total_feedback = sum(len(review) for _, review in feedback_data if review)
#     # # Use unique product_ids for count
#     # unique_products = set(item.get('product_id', '') for item in feedback_data)
#     # products_analyzed = len(unique_products)
    
#     # # Pre-calculate sentiment from ratings 
#     # sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
#     # product_ratings = {}
    
#     # for item in feedback_data:
#     #     rating = item.get('rating', 3)
#     #     product_id = item.get('product_id', 'unknown')
        
#     #     # Sentiment classification
#     #     if rating >= 4:
#     #         sentiment_counts["positive"] += 1
#     #     elif rating <= 2:
#     #         sentiment_counts["negative"] += 1
#     #     else:
#     #         sentiment_counts["neutral"] += 1
        
#     #     # Track product ratings
#     #     if product_id not in product_ratings:
#     #         product_ratings[product_id] = {
#     #             'name': item.get('product_name', 'Unknown'),
#     #             'ratings': [],
#     #             'reviews': []
#     #         }
#     #     product_ratings[product_id]['ratings'].append(rating)
#     #     product_ratings[product_id]['reviews'].extend(item.get('review', []))
    
#     # # Calculate percentages
#     # sentiment_percentages = {
#     #     "positive": round(sentiment_counts['positive']/total_feedback*100, 1) if total_feedback > 0 else 0,
#     #     "negative": round(sentiment_counts['negative']/total_feedback*100, 1) if total_feedback > 0 else 0,
#     #     "neutral": round(sentiment_counts['neutral']/total_feedback*100, 1) if total_feedback > 0 else 0
#     # }
    
#     # # Prepare condensed feedback summary for LLM (avoid token limits)
#     # feedback_summary = []
#     # for item in feedback_data[:30]:  # Increased limit for better analysis
#     #     feedback_summary.append({
#     #         "product": item.get('product_name', 'Unknown'),
#     #         "rating": item.get('rating', 3),
#     #         "review_snippet": ' '.join(item.get('review', [])[:30])  # First 30 words
#     #     })
#     system_prompt = """You are a strategic business analyst. 
# Analyze the feedback data and return ONLY a valid JSON object with detailed insights.
# No markdown formatting, no explanations outside the JSON.
# Respond with pure JSON starting with { and ending with }."""




#     user_prompt = f"""Analyze this product feedback data and provide strategic insights in JSON format.

# FEEDBACK DATA:
# {json.dumps(feedback_data[:100], indent=5)}  # Limit to first 50 items for token efficiency

# Return a JSON object with this exact structure:
# {{
#   "theme_sentiment": [
#     {{
#       "theme": "Quality",
#       "positive_mentions": "Count of positive mentions related to quality",
#       "negative_mentions": "Count of negative mentions related to quality",
#       "sentiment_score": "Sentiment score from -100 to 100"
#     }},
#     {{
#       "theme": "Price",
#       "positive_mentions": "Count of positive mentions related to price",
#       "negative_mentions": "Count of negative mentions related to price",
#       "sentiment_score": "Sentiment score from -100 to 100"
#     }},
#     {{
#       "theme": "Design",
#       "positive_mentions": "Count of positive mentions related to design",
#       "negative_mentions": "Count of negative mentions related to design",
#       "sentiment_score": "Sentiment score from -100 to 100"
#     }}
#   ],
#   "top_positive_drivers": [],
#   "top_negative_pain_points": [],
#   "product_risk_analysis": [
#     {{
#       "product": "Product Name",
#       "risk_score": "Risk score from 0 to 100",
#       "key_issues": [
#         "Issue 1",
#         "Issue 2",
#         "Issue 3"
#       ]
#     }}
#   ],
#   "management_actions": [
#     {{
#       "area": "Product Improvement",
#       "priority": "high",
#       "action": "Investigate and address quality control issues",
#       "expected_impact": "Improved product quality and higher customer satisfaction"
#     }}
#   ],
#   "meta": {{
#     "category": "category name",
#     "brands": [
#       "Name of all brands analyzed"
#     ],
#     "total_feedback": "total number of feedback=total count of positive sentiments + total count of negative sentiments + total count of neutral sentiments",
#     "products_analyzed": "total number of unique products"
#   }},
#   "sentiment_overview": {{
#     "positive": {{
#       "count": "total count of positive sentiments",
#       "percentage": 0
#     }},
#     "negative": {{
#       "count": "total count of negative sentiments",
#       "percentage": 100
#     }},
#     "neutral": {{
#       "count": "total count of neutral sentiments",
#       "percentage": 0
#     }}
#   }}
# }}

# Analyze the reviews carefully and extract real themes from the feedback provided."""

#     try:
#         #print(f"Invoking LLM with {total_feedback} feedback items...")
        
#         messages = [
#             SystemMessage(content=system_prompt),
#             HumanMessage(content=user_prompt)
#         ]
        
#         response = llm.invoke(messages)
#         print("DEBUG RAW RESPONSE:", response)
#         content = response.content if hasattr(response, 'content') else str(response)
        
#         #print(f"LLM Response length: {len(content)} chars")
#         #print(f"LLM Response preview: {content[:500]}")
        
#         if not content or content.strip() == "":
#             #print("WARNING: Empty response from LLM")
#             raise ValueError("Empty response from LLM")
        
#         # Clean markdown wrappers
#         content = content.strip()
#         if content.startswith('```'):
#             content = re.sub(r'^```(?:json)?\s*', '', content)
#             content = re.sub(r'\s*```$', '', content)
        
#         # Remove any leading/trailing whitespace
#         content = content.strip()
#         # Parse JSON
#         analysis_data = json.loads(content)
        
#         # Add pre-calculated metadata
#         # analysis_data['meta'] = {
#         #     "category": category,
#         #     "brands": brands,
#         #     "total_feedback": total_feedback,
#         #     "products_analyzed": products_analyzed
#         # }
        
#         # analysis_data['sentiment_overview'] = {
#         #     "positive": {"count": sentiment_counts['positive'], "percentage": sentiment_percentages['positive']},
#         #     "negative": {"count": sentiment_counts['negative'], "percentage": sentiment_percentages['negative']},
#         #     "neutral": {"count": sentiment_counts['neutral'], "percentage": sentiment_percentages['neutral']}
#         # }
        
#         print("✓ Successfully parsed LLM response")
#         return analysis_data
        
#     except json.JSONDecodeError as e:
#         print(f"JSON Parse Error: {e}")
#         print(f"Content preview: {content[:500] if content else 'EMPTY'}")
        
#         # Try to extract JSON from response
#         if content:
#             # Try to find JSON object in the response
#             match = re.search(r'\{[\s\S]*\}', content, re.DOTALL)
#             if match:
#                 try:
#                     extracted = json.loads(match.group(0))
#                     extracted['meta'] = {
#                         "category": category,
#                         "brands": brands,
#                         "total_feedback": total_feedback,
#                         "products_analyzed": products_analyzed
#                     }
#                     extracted['sentiment_overview'] = {
#                         "positive": {"count": sentiment_counts['positive'], "percentage": sentiment_percentages['positive']},
#                         "negative": {"count": sentiment_counts['negative'], "percentage": sentiment_percentages['negative']},
#                         "neutral": {"count": sentiment_counts['neutral'], "percentage": sentiment_percentages['neutral']}
#                     }
#                     print("✓ Extracted JSON from response")
#                     return extracted
#                 except Exception as extract_err:
#                     print(f"Failed to extract JSON: {extract_err}")
        
#         # Return fallback with pre-calculated data
#         print("⚠ Falling back to basic analysis")
#         return create_fallback_analysis(
#             category, brands, total_feedback, products_analyzed,
#             sentiment_counts, sentiment_percentages, product_ratings
#         )
    
#     except Exception as e:
#         print(f"LLM Error: {type(e).__name__}: {e}")
        
#         # Return fallback structure
#         print("⚠ Falling back to basic analysis due to error")
#         return create_fallback_analysis(
#             category, brands, total_feedback, products_analyzed,
#             sentiment_counts, sentiment_percentages, product_ratings
#         )


# def create_fallback_analysis(category, brands, total_feedback, products_analyzed,
#                              sentiment_counts, sentiment_percentages, product_ratings):
#     """Create a basic analysis when LLM fails"""
    
#     # Find risky products (avg rating < 3)
#     risky_products = []
#     top_products = []
    
#     for pid, data in product_ratings.items():
#         avg_rating = sum(data['ratings']) / len(data['ratings']) if data['ratings'] else 0
        
#         if avg_rating < 3:
#             risky_products.append({
#                 "product": data['name'],
#                 "risk_score": round((3 - avg_rating) * 33.3),  # Scale to 0-100
#                 "key_issues": ["Low customer satisfaction", "Below average ratings", "Potential quality concerns"]
#             })
#         elif avg_rating >= 4.5:
#             top_products.append({
#                 "product": data['name'],
#                 "average_rating": round(avg_rating, 1),
#                 "review_count": len(data['ratings'])
#             })
    
#     # Extract themes from actual reviews
#     all_reviews = []
#     for data in product_ratings.values():
#         all_reviews.extend(data['reviews'])
    
#     # Basic keyword analysis
#     quality_keywords = ['quality', 'top-notch', 'excellent', 'solid', 'build']
#     price_keywords = ['price', 'value', 'worth', 'expensive', 'cheap']
#     design_keywords = ['design', 'looks', 'elegant', 'stylish', 'size']
#     comfort_keywords = ['comfortable', 'comfort', 'long hours', 'adjustable']
#     performance_keywords = ['performance', 'sound', 'clarity', 'battery', 'fast', 'slow']
    
#     quality_pos = sum(1 for review in all_reviews if any(kw in review.lower() for kw in quality_keywords) and any(pos in review.lower() for pos in ['great', 'excellent', 'top', 'good', 'solid']))
#     quality_neg = sum(1 for review in all_reviews if any(kw in review.lower() for kw in quality_keywords) and any(neg in review.lower() for neg in ['poor', 'bad', 'disappointed', 'low']))
    
#     price_pos = sum(1 for review in all_reviews if any(kw in review.lower() for kw in price_keywords) and any(pos in review.lower() for pos in ['worth', 'value', 'great']))
#     price_neg = sum(1 for review in all_reviews if any(kw in review.lower() for kw in price_keywords) and any(neg in review.lower() for neg in ['expensive', 'overpriced', 'not worth']))
    
#     design_pos = sum(1 for review in all_reviews if any(kw in review.lower() for kw in design_keywords) and any(pos in review.lower() for pos in ['elegant', 'stylish', 'perfect', 'great', 'beautiful']))
#     design_neg = sum(1 for review in all_reviews if any(kw in review.lower() for kw in design_keywords) and any(neg in review.lower() for neg in ['poor', 'ugly', 'bad']))
    
#     # Calculate sentiment scores (-100 to 100)
#     quality_score = round(((quality_pos - quality_neg) / max(quality_pos + quality_neg, 1)) * 100) if (quality_pos + quality_neg) > 0 else 0
#     price_score = round(((price_pos - price_neg) / max(price_pos + price_neg, 1)) * 100) if (price_pos + price_neg) > 0 else 0
#     design_score = round(((design_pos - design_neg) / max(design_pos + design_neg, 1)) * 100) if (design_pos + design_neg) > 0 else 0
    
#     # Identify top positive drivers
#     positive_themes = []
#     if quality_pos > 0:
#         positive_themes.append({"theme": "Product Quality", "frequency": quality_pos, "impact_level": "high"})
#     if price_pos > 0:
#         positive_themes.append({"theme": "Value for Money", "frequency": price_pos, "impact_level": "high"})
#     if design_pos > 0:
#         positive_themes.append({"theme": "Design & Aesthetics", "frequency": design_pos, "impact_level": "medium"})
    
#     comfort_mentions = sum(1 for review in all_reviews if any(kw in review.lower() for kw in comfort_keywords))
#     if comfort_mentions > 0:
#         positive_themes.append({"theme": "Comfort", "frequency": comfort_mentions, "impact_level": "high"})
    
#     sound_mentions = sum(1 for review in all_reviews if 'sound' in review.lower() or 'audio' in review.lower())
#     if sound_mentions > 0:
#         positive_themes.append({"theme": "Sound Quality", "frequency": sound_mentions, "impact_level": "high"})
    
#     # Sort by frequency and take top ones
#     positive_themes.sort(key=lambda x: x['frequency'], reverse=True)
    
#     # Identify negative pain points
#     negative_themes = []
#     affected_products_list = [data['name'] for pid, data in product_ratings.items() 
#                              if sum(data['ratings']) / len(data['ratings']) < 3]
    
#     battery_issues = sum(1 for review in all_reviews if 'battery' in review.lower() and any(neg in review.lower() for neg in ['drain', 'poor', 'fast', 'short']))
#     if battery_issues > 0:
#         negative_themes.append({
#             "theme": "Battery Life Issues",
#             "frequency": battery_issues,
#             "affected_products": affected_products_list
#         })
    
#     performance_issues = sum(1 for review in all_reviews if any(word in review.lower() for word in ['slow', 'lag', 'unresponsive', 'poor performance']))
#     if performance_issues > 0:
#         negative_themes.append({
#             "theme": "Performance Problems",
#             "frequency": performance_issues,
#             "affected_products": affected_products_list
#         })
    
#     if quality_neg > 0:
#         negative_themes.append({
#             "theme": "Quality Concerns",
#             "frequency": quality_neg,
#             "affected_products": affected_products_list
#         })
    
#     return {
#         "meta": {
#             "category": category,
#             "brands": brands,
#             "total_feedback": total_feedback,
#             "products_analyzed": products_analyzed
#         },
#         "sentiment_overview": {
#             "positive": {"count": sentiment_counts['positive'], "percentage": sentiment_percentages['positive']},
#             "negative": {"count": sentiment_counts['negative'], "percentage": sentiment_percentages['negative']},
#             "neutral": {"count": sentiment_counts['neutral'], "percentage": sentiment_percentages['neutral']}
#         },
#         "theme_sentiment": [
#             {"theme": "Quality", "positive_mentions": quality_pos, "negative_mentions": quality_neg, "sentiment_score": quality_score},
#             {"theme": "Price", "positive_mentions": price_pos, "negative_mentions": price_neg, "sentiment_score": price_score},
#             {"theme": "Design", "positive_mentions": design_pos, "negative_mentions": design_neg, "sentiment_score": design_score}
#         ],
#         "top_positive_drivers": positive_themes[:5] if positive_themes else [
#             {"theme": "High Customer Ratings", "frequency": sentiment_counts['positive'], "impact_level": "high"}
#         ],
#         "top_negative_pain_points": negative_themes if negative_themes else [
#             {"theme": "Low Ratings", "frequency": sentiment_counts['negative'], "affected_products": affected_products_list}
#         ],
#         "product_risk_analysis": risky_products if risky_products else [
#             {"product": "No high-risk products identified", "risk_score": 0, "key_issues": ["All products performing within acceptable range"]}
#         ],
#         "management_actions": [
#             {
#                 "area": "Product Quality Monitoring",
#                 "priority": "high" if sentiment_counts['negative'] > total_feedback * 0.3 else "medium",
#                 "action": "Review low-rated products and implement quality improvements based on customer feedback",
#                 "expected_impact": "Reduced negative reviews and improved customer satisfaction scores"
#             },
#             {
#                 "area": "Customer Experience",
#                 "priority": "high",
#                 "action": "Address specific pain points identified in negative reviews, particularly for Samsung Galaxy Tab S6",
#                 "expected_impact": "Decreased return rates and improved brand perception"
#             },
#             {
#                 "area": "Product Portfolio",
#                 "priority": "medium",
#                 "action": "Leverage success of Sony and Razer products to guide future procurement and marketing strategies",
#                 "expected_impact": "Increased sales of high-performing product lines"
#             }
#         ] + ([{
#             "area": "System Analysis",
#             "priority": "low",
#             "action": "Note: This analysis used fallback method due to LLM parsing issues",
#             "expected_impact": "Consider reviewing LLM configuration for enhanced insights"
#         }])
#     }


# # ====================
# # CREATE AGENTS
# # ====================

# def get_user_agent():
#     """Create and return user feedback analysis agent using LangGraph"""
#     return create_react_agent(llm, tools=[analyze_user_feedback])


# # ====================
# # AGENT EXECUTION FUNCTIONS
# # ====================

# def run_user_analysis(feedback_data: list[dict]) -> str:
#     """
#     Run user feedback analysis on provided feedback data
    
#     Args:
#         feedback_data: List of feedback dictionaries
        
#     Returns:
#         Analysis report as string
#     """
#     agent = get_user_agent()
#     feedback_json = json.dumps(feedback_data, indent=2)
    
#     result = agent.invoke({
#         "messages": [
#             HumanMessage(content=f"Analyze this product feedback from a user perspective using the analyze_user_feedback tool:\n{feedback_json}")
#         ]
#     })
    
#     final_message = result["messages"][-1]
#     return final_message.content if hasattr(final_message, 'content') else str(final_message)


# def run_management_analysis(feedback_data: list[dict]) -> dict:
#     """
#     Run management insights analysis - USES DIRECT LLM CALL
    
#     Args:
#         feedback_data: List of feedback dictionaries
        
#     Returns:
#         Management insights report as dict
#     """
#     return run_management_analysis_direct(feedback_data)



"""
Simplified Agent System for Feedback Analysis
Compatible with LangChain 1.2.0
"""

from langchain_core.tools import tool
#from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage
from fdbk_analysis.llm_config import llm,llm1
import json
import re



def run_user_analysis(feedback_data: list[dict]) -> str:
    """
    Analyze product feedback from the user's perspective.
    Uses plain chat model (no function calling).
    """
    if not feedback_data:
        return "No feedback data available for analysis."

    feedback_json = json.dumps(feedback_data, indent=2)

    prompt = f"""
You are an AI content specialist analyzing customer product reviews
to generate friendly & clear product summaries.

Analyze the following feedback from USER perspective:

Feedback Data:
{feedback_json}

Please provide:
-  Average rating (1–5)
-  2–3 short highlights (mix of positive and constructive points)
-  One concise summary sentence about sentiment

Output Format (IMPORTANT — follow exactly):
-------------------------------------
Product Name: <name>
Average Rating: <rating>
Summary: <short sentiment>
Highlights:
 - "<review 1>"
 - "<review 2>"
 - "<review 3>"
-------------------------------------
"""

    response = llm1.invoke([HumanMessage(content=prompt)])
    return response.content if hasattr(response, "content") else str(response)

# ====================
# DIRECT LLM CALL FOR MANAGEMENT ANALYSIS
# ====================

def run_management_analysis_direct(feedback_data: list[dict]) -> dict:
    """
    Direct LLM call without agent wrapper for reliable JSON output.
    
    Args:
        feedback_data: List of feedback dictionaries
        
    Returns:
        Management insights as dict
    """
    if not feedback_data:
        raise ValueError("No feedback data provided")
    
    system_prompt = """You are a strategic business analyst. 
Analyze the feedback data and return ONLY a valid JSON object with detailed insights.
No markdown formatting, no explanations outside the JSON.
Respond with pure JSON starting with { and ending with }."""




    user_prompt = f"""Analyze this product feedback data and provide strategic insights in JSON format.

FEEDBACK DATA:
{json.dumps(feedback_data[:100], indent=5)}  # Limit to first 50 items for token efficiency

Return a JSON object with this exact structure:
{{
  "theme_sentiment": [
    {{
      "theme": "Quality",
      "positive_mentions": "Count of positive mentions related to quality",
      "negative_mentions": "Count of negative mentions related to quality",
      "sentiment_score": "Sentiment score from -100 to 100"
    }},
    {{
      "theme": "Price",
      "positive_mentions": "Count of positive mentions related to price",
      "negative_mentions": "Count of negative mentions related to price",
      "sentiment_score": "Sentiment score from -100 to 100"
    }},
    {{
      "theme": "Design",
      "positive_mentions": "Count of positive mentions related to design",
      "negative_mentions": "Count of negative mentions related to design",
      "sentiment_score": "Sentiment score from -100 to 100"
    }}
  ],
  "top_positive_drivers": [],
  "top_negative_pain_points": [],
  "product_risk_analysis": [
    {{
      "product": "Product Name",
      "risk_score": "Risk score from 0 to 100",
      "key_issues": [
        "Issue 1",
        "Issue 2",
        "Issue 3"
      ]
    }}
  ],
  "management_actions": [
    {{
      "area": "Product Improvement",
      "priority": "high",
      "action": "Investigate and address quality control issues",
      "expected_impact": "Improved product quality and higher customer satisfaction"
    }}
  ],
  "meta": {{
    "category": "category name",
    "brands": [
      "Name of all brands analyzed"
    ],
    "total_feedback": "total number of feedback=total count of positive sentiments + total count of negative sentiments + total count of neutral sentiments",
    "products_analyzed": "total number of unique products"
  }},
  "sentiment_overview": {{
    "positive": {{
      "count": "total count of positive sentiments",
      "percentage": 0
    }},
    "negative": {{
      "count": "total count of negative sentiments",
      "percentage": 100
    }},
    "neutral": {{
      "count": "total count of neutral sentiments",
      "percentage": 0
    }}
  }}
}}

Analyze the reviews carefully and extract real themes from the feedback provided."""

    try:
        #print(f"Invoking LLM with {total_feedback} feedback items...")
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = llm.invoke(messages)
        print("DEBUG RAW RESPONSE:", response)
        content = response.content if hasattr(response, 'content') else str(response)
        
        
        if not content or content.strip() == "":
            #print("WARNING: Empty response from LLM")
            raise ValueError("Empty response from LLM")
        
        # Clean markdown wrappers
        content = content.strip()
        if content.startswith('```'):
            content = re.sub(r'^```(?:json)?\s*', '', content)
            content = re.sub(r'\s*```$', '', content)
        
        # Remove any leading/trailing whitespace
        content = content.strip()
        # Parse JSON
        analysis_data = json.loads(content)
        
        print("✓ Successfully parsed LLM response")
        return analysis_data
        
        
    except Exception as e:
        print(f"LLM Error: {type(e).__name__}: {e}")
        
def run_management_analysis(feedback_data: list[dict]) -> dict:
    """
    Run management insights analysis - USES DIRECT LLM CALL
    
    Args:
        feedback_data: List of feedback dictionaries
        
    Returns:
        Management insights report as dict
    """
    return run_management_analysis_direct(feedback_data)