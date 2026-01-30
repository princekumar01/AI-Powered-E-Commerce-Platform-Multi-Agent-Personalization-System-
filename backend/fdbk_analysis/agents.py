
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
{json.dumps(feedback_data)}  # Limit to first 50 items for token efficiency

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
        #print("DEBUG RAW RESPONSE:", response)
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
        
        #print("✓ Successfully parsed LLM response")
        return analysis_data
        
        
    except Exception as e:
        print(f"LLM Error: {type(e).__name__}: {e}")

        return {
        "error": "Management analysis failed",
        "reason": str(e),
        "meta": {
            "total_feedback": len(feedback_data) if feedback_data else 0
            }
        }

        
def run_management_analysis(feedback_data: list[dict]) -> dict:
    """
    Run management insights analysis - USES DIRECT LLM CALL
    
    Args:
        feedback_data: List of feedback dictionaries
        
    Returns:
        Management insights report as dict
    """
    return run_management_analysis_direct(feedback_data)