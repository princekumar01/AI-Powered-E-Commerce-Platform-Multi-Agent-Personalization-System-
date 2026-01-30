"""
Personalization Agent - Independent AI Agent for E-Commerce Recommendations
Uses LangChain + Ollama + FAISS Vector Search + Collaborative Filtering
"""

import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from sklearn.metrics.pairwise import cosine_similarity

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc

from langchain_community.llms import Ollama
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.tools import Tool
from langchain_core.prompts import PromptTemplate

from db__conn.session import get_db_session
from prsnl_discount.prsnl_schema import User, UserInteraction, UserPurchase, Product, UserSearchHistory


class PersonalizationAgent:
    """
    Agent 2: Personalization Agent - Independent Recommendations

    Features:
    - User behavior tracking and analysis
    - Collaborative filtering recommendations
    - Content-based filtering using product embeddings
    - Hybrid recommendation system
    - Independent FAISS vector database
    - Terminal logging for monitoring
    """

    def __init__(self):
        # print("\n" + "="*60)
        # print("INITIALIZING PERSONALIZATION AGENT")
        # print("="*60)

        # Setup logging
        self._setup_logging()

        # Initialize database session
        self.db = get_db_session()
        #print("Database connection established")

        # Load products for content-based recommendations
        self._load_products()
        #print(f"Loaded {len(self.products_df)} products")

        # Initialize independent embedding model
        #print("\nLoading independent embedding model...")
        self.embedding_model = SentenceTransformer('paraphrase-MiniLM-L6-v2')
        #print("Independent embedding model ready")

        # Build independent FAISS index for content-based filtering
        #print("\nBuilding independent FAISS vector index...")
        self._build_product_index()
        #print("Independent vector index created")

        # Load user interaction data
        self._load_user_data()
        #print(f"Loaded data for {len(self.user_ids)} users")

        # Initialize Ollama LLM
        #print("\nConnecting to Ollama LLM...")
        self.llm = Ollama(
            model="llama3.2",
            base_url="http://localhost:11434",
            temperature=0.1
        )
        #print("LLM connected")

        # Create agent with tools
        #print("\nSetting up agent tools...")
        self.agent = self._create_agent()
        #print("Agent ready with 5 tools")

        # print("\n" + "="*60)
        # print("PERSONALIZATION AGENT INITIALIZED SUCCESSFULLY")
        # print("="*60 + "\n")
        # In-memory user profile embeddings for fast lookup
        self.user_profile_embeddings: Dict[int, np.ndarray] = {}

    def _setup_logging(self):
        """Setup terminal logging for the agent"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - PersonalizationAgent - %(levelname)s - %(message)s',
            handlers=[logging.StreamHandler()]
        )
        self.logger = logging.getLogger('PersonalizationAgent')

    def _load_products(self):
        """Load products from database for content-based filtering"""
        products = self.db.query(Product).all()
        self.products_df = pd.DataFrame([{
            'sku': p.sku,
            'name': p.name,
            'brand': p.brand or '',
            'category': p.category,
            'price': p.price,
            'description': p.description or '',
            'tags': p.tags or ''
        } for p in products])

        # Create text representations for embeddings
        self.product_texts = []
        for _, row in self.products_df.iterrows():
            text = f"{row['brand']} {row['name']} {row['description']} {row['category']} {row['tags']}"
            self.product_texts.append(text)

    def _build_product_index(self):
        """Build independent FAISS index for product similarity"""
        if self.product_texts:
            embeddings = self.embedding_model.encode(self.product_texts)
            dimension = embeddings.shape[1]
            self.product_index = faiss.IndexFlatL2(dimension)
            self.product_index.add(embeddings.astype('float32'))
        else:
            # Fallback for empty products
            dimension = 384  # Default for paraphrase-MiniLM-L6-v2
            self.product_index = faiss.IndexFlatL2(dimension)

    def _load_user_data(self):
        """Load user interaction data for collaborative filtering"""
        # Get all users
        users = self.db.query(User).all()
        self.user_ids = [u.user_id for u in users]

        # Build user-item interaction matrix
        self._build_interaction_matrix()

    def _build_interaction_matrix(self):
        """Build user-item interaction matrix for collaborative filtering"""
        interactions = self.db.query(UserInteraction).all()

        if not interactions:
            # Create empty matrix if no interactions
            self.interaction_matrix = np.zeros((len(self.user_ids), len(self.products_df)))
            self.user_item_df = pd.DataFrame()
            return

        # Create interaction DataFrame
        interaction_data = []
        for interaction in interactions:
            interaction_data.append({
                'user_id': interaction.user_id,
                'product_id': interaction.product_id,
                'interaction_type': interaction.interaction_type,
                'timestamp': interaction.timestamp
            })

        df = pd.DataFrame(interaction_data)

        # Create user-item matrix (simplified: 1 for any interaction)
        self.interaction_matrix = np.zeros((len(self.user_ids), len(self.products_df)))

        for _, row in df.iterrows():
            user_idx = self.user_ids.index(row['user_id'])
            product_idx = self.products_df[self.products_df['sku'] == row['product_id']].index
            if len(product_idx) > 0:
                self.interaction_matrix[user_idx, product_idx[0]] = 1

        self.user_item_df = df

    def _track_interaction(self, user_id: int, product_id: str, interaction_type: str) -> str:
        """Tool 1: Track user interaction"""
        self.logger.info(f"Tracking interaction: User {user_id}, Product {product_id}, Type {interaction_type}")

        try:
            # Create interaction record
            interaction = UserInteraction(
                user_id=user_id,
                product_id=product_id,
                interaction_type=interaction_type,
                timestamp=datetime.utcnow()
            )
            self.db.add(interaction)
            self.db.commit()

            # Update interaction matrix
            self._update_interaction_matrix(user_id, product_id)

            self.logger.info("Interaction tracked successfully")
            return f"Successfully tracked {interaction_type} for user {user_id} on product {product_id}"

        except Exception as e:
            #self.logger.error(f"Error tracking interaction: {str(e)}")
            return f"Error tracking interaction: {str(e)}"

    def _update_interaction_matrix(self, user_id: int, product_id: str):
        """Update the interaction matrix after new interaction"""
        if user_id in self.user_ids:
            user_idx = self.user_ids.index(user_id)
            product_row = self.products_df[self.products_df['sku'] == product_id]
            if not product_row.empty:
                product_idx = product_row.index[0]
                self.interaction_matrix[user_idx, product_idx] = 1

    def _get_user_history(self, user_id: int) -> List[str]:
        """Tool 2: Get user interaction history"""
        #self.logger.info(f"Retrieving history for user {user_id}")

        try:
            interactions = self.db.query(UserInteraction).filter(
                UserInteraction.user_id == user_id
            ).order_by(desc(UserInteraction.timestamp)).limit(20).all()

            history = []
            for interaction in interactions:
                product = self.db.query(Product).filter(Product.sku == interaction.product_id).first()
                if product:
                    history.append(f"{interaction.interaction_type}: {product.name}")

           # self.logger.info(f"Retrieved {len(history)} interactions")
            return history

        except Exception as e:
            self.logger.error(f"Error retrieving user history: {str(e)}")
            return []

    def _get_collaborative_recommendations(self, user_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Tool 3: Collaborative filtering recommendations"""
        #self.logger.info(f"Generating collaborative recommendations for user {user_id}")

        try:
            if user_id not in self.user_ids:
                #self.logger.warning(f"User {user_id} not found in user_ids list")
                # Try to add user dynamically
                user = self.db.query(User).filter(User.user_id == user_id).first()
                if user:
                    #self.logger.info(f"Found user {user_id} in database, adding to user_ids")
                    self.user_ids.append(user_id)
                    # Rebuild interaction matrix to include new user
                    self._build_interaction_matrix()
                else:
                   # self.logger.warning(f"User {user_id} not found in database")
                    return self._get_popular_items(top_k)

            user_idx = self.user_ids.index(user_id)
            user_vector = self.interaction_matrix[user_idx]

            if np.sum(user_vector) == 0:
                #self.logger.info("No user interactions found, returning popular items")
                return self._get_popular_items(top_k)

            # Calculate similarity with other users
            similarities = cosine_similarity([user_vector], self.interaction_matrix)[0]

            # Get top similar users (excluding self)
            similar_users_idx = np.argsort(similarities)[::-1][1:top_k+1]

            # Get items liked by similar users but not by target user
            recommendations = []
            for sim_user_idx in similar_users_idx:
                sim_user_vector = self.interaction_matrix[sim_user_idx]
                new_items = sim_user_vector - user_vector
                new_item_indices = np.where(new_items > 0)[0]

                for item_idx in new_item_indices[:top_k]:
                    if len(recommendations) >= top_k:
                        break
                    product = self.products_df.iloc[item_idx]
                    recommendations.append(self._product_to_dict(product))

            #self.logger.info(f"Generated {len(recommendations)} collaborative recommendations")
            return recommendations[:top_k]

        except Exception as e:
            #self.logger.error(f"Error in collaborative recommendations: {str(e)}")
            return []

    def _get_content_based_recommendations(self, user_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Tool 4: Content-based filtering recommendations"""
        #self.logger.info(f"Generating content-based recommendations for user {user_id}")

        try:
            # Get user's liked products
            user_liked_products = self._get_user_liked_products(user_id)

            if not user_liked_products:
                #self.logger.info("No liked products found, returning popular items")
                return self._get_popular_items(top_k)

            # Get embeddings for liked products
            liked_texts = [self.product_texts[self.products_df[self.products_df['sku'] == sku].index[0]]
                          for sku in user_liked_products if sku in self.products_df['sku'].values]

            if not liked_texts:
                return self._get_popular_items(top_k)

            liked_embeddings = self.embedding_model.encode(liked_texts)
            user_profile = np.mean(liked_embeddings, axis=0)

            # Find similar products
            user_profile = user_profile.reshape(1, -1)
            distances, indices = self.product_index.search(user_profile.astype('float32'), top_k * 2)

            recommendations = []
            for idx in indices[0]:
                product = self.products_df.iloc[idx]
                if product['sku'] not in user_liked_products:
                    recommendations.append(self._product_to_dict(product))
                    if len(recommendations) >= top_k:
                        break

            #self.logger.info(f"Generated {len(recommendations)} content-based recommendations")
            return recommendations

        except Exception as e:
            #self.logger.error(f"Error in content-based recommendations: {str(e)}")
            return []

    def get_realtime_suggestions_from_queries(self, queries: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """Generate real-time suggestions from recent search queries by encoding them and finding similar products."""
        try:
            if not queries:
                return self._get_popular_items(top_k)
            text = " ".join([q for q in queries if q])
            query_emb = self.embedding_model.encode([text])
            distances, indices = self.product_index.search(query_emb.astype('float32'), top_k * 2)
            results: List[Dict[str, Any]] = []
            for idx in indices[0]:
                product = self.products_df.iloc[idx]
                results.append(self._product_to_dict(product))
                if len(results) >= top_k:
                    break
            return results
        except Exception as e:
            #self.logger.error(f"Error generating real-time suggestions: {str(e)}")
            return []

    def update_user_profile_embedding(self, user_id: int) -> None:
        """Update or create a long-term user profile embedding from search history."""
        try:
            history_rows = self.db.query(UserSearchHistory).filter(UserSearchHistory.user_id == user_id).all()
            if not history_rows:
                self.user_profile_embeddings.pop(user_id, None)
                return
            combined_texts = []
            for h in history_rows:
                # weight by count (repeat text)
                combined_texts.extend([h.search_text] * max(1, int(h.search_count)))
            text = " ".join(combined_texts)
            emb = self.embedding_model.encode([text])
            self.user_profile_embeddings[user_id] = emb[0]
        except Exception as e:
            pass
            #self.logger.error(f"Error updating user profile embedding: {str(e)}")

    def _get_hybrid_recommendations(self, user_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Tool 5: Comprehensive hybrid recommendations using ALL user data sources"""
        #self.logger.info(f"Generating comprehensive hybrid recommendations for user {user_id}")

        try:
            # 1. Collaborative filtering (based on similar users' interactions)
            collab_recs = self._get_collaborative_recommendations(user_id, top_k * 2)
            #self.logger.info(f"Collaborative: {len(collab_recs)} recommendations")

            # 2. Content-based filtering (based on user's liked products)
            content_recs = self._get_content_based_recommendations(user_id, top_k * 2)
            #self.logger.info(f"Content-based: {len(content_recs)} recommendations")

            # 3. Search history based recommendations
            search_recs = self._get_search_based_recommendations(user_id, top_k)
            #self.logger.info(f"Search-based: {len(search_recs)} recommendations")

            # 4. Purchase history based recommendations (similar to purchased items)
            purchase_recs = self._get_purchase_based_recommendations(user_id, top_k)
            #self.logger.info(f"Purchase-based: {len(purchase_recs)} recommendations")

            # Combine all recommendations with weighted scoring
            all_recs_with_scores = []
            
            # Weight: Collaborative = 3, Content = 3, Search = 2, Purchase = 2
            for rec in collab_recs:
                rec['score'] = rec.get('score', 0) + 3
                all_recs_with_scores.append(rec)
            
            for rec in content_recs:
                # Check if already exists
                existing = next((r for r in all_recs_with_scores if r['sku'] == rec['sku']), None)
                if existing:
                    existing['score'] += 3
                else:
                    rec['score'] = rec.get('score', 0) + 3
                    all_recs_with_scores.append(rec)
            
            for rec in search_recs:
                existing = next((r for r in all_recs_with_scores if r['sku'] == rec['sku']), None)
                if existing:
                    existing['score'] += 2
                else:
                    rec['score'] = rec.get('score', 0) + 2
                    all_recs_with_scores.append(rec)
            
            for rec in purchase_recs:
                existing = next((r for r in all_recs_with_scores if r['sku'] == rec['sku']), None)
                if existing:
                    existing['score'] += 2
                else:
                    rec['score'] = rec.get('score', 0) + 2
                    all_recs_with_scores.append(rec)

            # Sort by score and return top_k
            all_recs_with_scores.sort(key=lambda x: x.get('score', 0), reverse=True)
            
            # Remove score from final output and deduplicate
            seen_skus = set()
            unique_recs = []
            for rec in all_recs_with_scores:
                if rec['sku'] not in seen_skus:
                    # Remove score before returning
                    rec.pop('score', None)
                    unique_recs.append(rec)
                    seen_skus.add(rec['sku'])
                    if len(unique_recs) >= top_k:
                        break

            #self.logger.info(f"Generated {len(unique_recs)} comprehensive hybrid recommendations")
            return unique_recs

        except Exception as e:
            #self.logger.error(f"Error in hybrid recommendations: {str(e)}")
            return []

    def _get_search_based_recommendations(self, user_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Generate recommendations based on user's search history"""
        #self.logger.info(f"Generating search-based recommendations for user {user_id}")
        
        try:
            # Get user's search history from database
            search_history = self.db.query(UserSearchHistory).filter(
                UserSearchHistory.user_id == user_id
            ).order_by(desc(UserSearchHistory.search_count)).limit(10).all()
            
            if not search_history:
                #self.logger.info("No search history found")
                return []
            
            # Combine search queries weighted by search count
            search_texts = []
            for history in search_history:
                # Repeat text based on search count for weighting
                search_texts.extend([history.search_text] * min(int(history.search_count), 5))
            
            if not search_texts:
                return []
            
            # Create embedding from search history
            combined_text = " ".join(search_texts)
            query_embedding = self.embedding_model.encode([combined_text])
            
            # Find similar products using FAISS
            distances, indices = self.product_index.search(query_embedding.astype('float32'), top_k * 2)
            
            recommendations = []
            for idx in indices[0]:
                if idx < len(self.products_df):
                    product = self.products_df.iloc[idx]
                    recommendations.append(self._product_to_dict(product))
                    if len(recommendations) >= top_k:
                        break
            
            #self.logger.info(f"Generated {len(recommendations)} search-based recommendations")
            return recommendations
            
        except Exception as e:
            #self.logger.error(f"Error in search-based recommendations: {str(e)}")
            return []

    def _get_purchase_based_recommendations(self, user_id: int, top_k: int = 5) -> List[Dict[str, Any]]:
        """Generate recommendations based on user's purchase history (similar products)"""
        #self.logger.info(f"Generating purchase-based recommendations for user {user_id}")
        
        try:
            # Get user's purchase history
            purchases = self.db.query(UserPurchase).filter(
                UserPurchase.user_id == user_id
            ).order_by(desc(UserPurchase.timestamp)).limit(10).all()
            
            if not purchases:
                self.logger.info("No purchase history found")
                return []
            
            purchased_skus = [p.product_id for p in purchases]
            
            # Get embeddings for purchased products
            purchased_texts = []
            for sku in purchased_skus:
                product_row = self.products_df[self.products_df['sku'] == sku]
                if not product_row.empty:
                    idx = product_row.index[0]
                    if idx < len(self.product_texts):
                        purchased_texts.append(self.product_texts[idx])
            
            if not purchased_texts:
                return []
            
            # Create user profile from purchased products
            purchased_embeddings = self.embedding_model.encode(purchased_texts)
            user_profile = np.mean(purchased_embeddings, axis=0).reshape(1, -1)
            
            # Find similar products
            distances, indices = self.product_index.search(user_profile.astype('float32'), top_k * 3)
            
            recommendations = []
            for idx in indices[0]:
                if idx < len(self.products_df):
                    product = self.products_df.iloc[idx]
                    # Don't recommend already purchased products
                    if product['sku'] not in purchased_skus:
                        recommendations.append(self._product_to_dict(product))
                        if len(recommendations) >= top_k:
                            break
            
            #self.logger.info(f"Generated {len(recommendations)} purchase-based recommendations")
            return recommendations
            
        except Exception as e:
            #self.logger.error(f"Error in purchase-based recommendations: {str(e)}")
            return []

    def _get_user_liked_products(self, user_id: int) -> List[str]:
        """Get products liked by user (purchased or highly interacted)"""
        try:
            # Get purchased products
            purchases = self.db.query(UserPurchase).filter(UserPurchase.user_id == user_id).all()
            purchased_skus = [p.product_id for p in purchases]

            # Get highly interacted products (multiple interactions)
            interactions = self.db.query(UserInteraction).filter(
                and_(UserInteraction.user_id == user_id,
                     UserInteraction.interaction_type.in_(['view', 'cart_add']))
            ).all()

            interaction_counts = {}
            for interaction in interactions:
                interaction_counts[interaction.product_id] = interaction_counts.get(interaction.product_id, 0) + 1

            # Products with 2+ interactions
            highly_interacted = [sku for sku, count in interaction_counts.items() if count >= 2]

            return list(set(purchased_skus + highly_interacted))

        except Exception as e:
            #self.logger.error(f"Error getting user liked products: {str(e)}")
            return []

    def _get_popular_items(self, top_k: int = 5) -> List[Dict[str, Any]]:
        """Fallback: Get popular items when no user data available"""
        try:
            # Simple popularity based on interaction count
            if not self.user_item_df.empty and 'product_id' in self.user_item_df.columns:
                interaction_counts = self.user_item_df['product_id'].value_counts().head(top_k)

                recommendations = []
                for sku in interaction_counts.index:
                    product = self.products_df[self.products_df['sku'] == sku]
                    if not product.empty:
                        recommendations.append(self._product_to_dict(product.iloc[0]))
                
                if recommendations:
                    return recommendations

            # Ultimate fallback: return first N products
            if not self.products_df.empty:
                return [self._product_to_dict(self.products_df.iloc[i])
                       for i in range(min(top_k, len(self.products_df)))]
            
            return []

        except Exception as e:
            #self.logger.error(f"Error in _get_popular_items: {str(e)}")
            # Ultimate fallback: return first N products
            if not self.products_df.empty:
                return [self._product_to_dict(self.products_df.iloc[i])
                       for i in range(min(top_k, len(self.products_df)))]
            return []

    def _product_to_dict(self, product_row) -> Dict[str, Any]:
        """Convert product DataFrame row to dict with proper type conversion"""
        tags = []
        if isinstance(product_row.get("tags"), str):
            tags = [str(t) for t in product_row["tags"].split("|") if t]

        return {
            "sku": str(product_row.get("sku")) if product_row.get("sku") is not None else "",
            "name": str(product_row.get("name")) if product_row.get("name") is not None else "",
            "brand": str(product_row.get("brand", "")) if product_row.get("brand") else "",
            "category": str(product_row.get("category")) if product_row.get("category") is not None else "",
            "price": float(product_row.get("price", 0)) if product_row.get("price") is not None else 0.0,
            "description": str(product_row.get("description", "")) if product_row.get("description") else "",
            "tags": tags,
        }

    def _create_agent(self):
        """Create LangChain agent with tools"""

        tools = [
            Tool(
                name="track_interaction",
                func=lambda params: self._track_interaction(*[int(x.strip()) if x.strip().isdigit() else x.strip().strip("'\"") for x in params.split(',')]),
                description="Track user interaction. Input: 'user_id,product_sku,interaction_type' (e.g., '1,P001,view'). Returns: confirmation message."
            ),
            Tool(
                name="get_user_history",
                func=lambda user_id: self._get_user_history(int(user_id)),
                description="Get user interaction history. Input: user_id (e.g., '1'). Returns: list of user interactions."
            ),
            Tool(
                name="get_collaborative_recommendations",
                func=lambda params: self._get_collaborative_recommendations(*[int(x) for x in params.split(',')]),
                description="Get collaborative filtering recommendations. Input: 'user_id,top_k' (e.g., '1,5'). Returns: list of recommended products."
            ),
            Tool(
                name="get_content_based_recommendations",
                func=lambda params: self._get_content_based_recommendations(*[int(x) for x in params.split(',')]),
                description="Get content-based recommendations. Input: 'user_id,top_k' (e.g., '1,5'). Returns: list of recommended products."
            ),
            Tool(
                name="get_hybrid_recommendations",
                func=lambda params: self._get_hybrid_recommendations(*[int(x) for x in params.split(',')]),
                description="Get hybrid recommendations. Input: 'user_id,top_k' (e.g., '1,5'). Returns: list of recommended products."
            )
        ]

        template = """You are a helpful e-commerce personalization assistant.

Available tools:
{tools}

CRITICAL RULES:
1. Action must be ONLY the tool name, nothing else
2. Action Input must be on the next line with just the input value
3. Do NOT include parentheses or parameters in Action line

CORRECT FORMAT:
Question: user's question
Thought: what should I do
Action: get_hybrid_recommendations
Action Input: 1,5
Observation: [tool result]
Thought: I have the answer
Final Answer: response to user

WRONG FORMAT (DO NOT DO THIS):
Action: get_hybrid_recommendations(user_id=1)  WRONG
Action: get_hybrid_recommendations("1,5")     WRONG

RIGHT FORMAT:
Action: get_hybrid_recommendations           CORRECT
Action Input: 1,5                            CORRECT

Available tool names: {tool_names}

Begin!

Question: {input}
{agent_scratchpad}"""

        prompt = PromptTemplate(
            template=template,
            input_variables=["input", "agent_scratchpad", "tools", "tool_names"]
        )

        agent = create_react_agent(
            llm=self.llm,
            tools=tools,
            prompt=prompt
        )

        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            max_iterations=3,
            handle_parsing_errors=True,
            return_intermediate_steps=False
        )

        return agent_executor

    def query(self, user_query: str) -> str:
        """
        Main entry point: Process user query and return response
        """
        # print("\n" + "="*60)
        # print(f"USER QUERY: {user_query}")
        # print("="*60)

        try:
            response = self.agent.invoke({"input": user_query})

            # print("\n" + "="*60)
            # print("AGENT RESPONSE:")
            # print("="*60)
            # print(response['output'])
            # print("="*60 + "\n")

            return response['output']

        except Exception as e:
            error_msg = f"❌ Error: {str(e)}"
#            print(error_msg)
            return error_msg

    def close(self):
        """Clean up database connection"""
        if hasattr(self, 'db'):
            self.db.close()


def main():
    """
    Simple terminal test for Personalization Agent
    """
    # print("\n" + "="*20)
    # print("E-COMMERCE PERSONALIZATION AGENT - TERMINAL TEST")
    # print("="*20 + "\n")

    agent = None
    try:
        # Initialize agent
        agent = PersonalizationAgent()

        # Test queries
        test_queries = [
            "Get hybrid recommendations for user 1",
            "Track that user 1 viewed product P001",
            "What is user 1's interaction history?",
            "Get collaborative recommendations for user 1"
        ]

        # print("\nRunning test queries...\n")

        for i, query in enumerate(test_queries, 1):
            # print(f"\n{'='*60}")
            # print(f"TEST {i}/{len(test_queries)}")
            # print(f"{'='*60}")

            agent.query(query)

            if i < len(test_queries):
                input("\n⏸️  Press Enter to continue to next test...")

            # print("\n" + "="*60)
            # print("ALL TESTS COMPLETED")
            # print("="*60 + "\n")

    except Exception as e:
        pass
    #    print(f"Error during testing: {str(e)}")
    finally:
        if agent:
            agent.close()


if __name__ == "__main__":
    main()
