"""
Product Catalog Agent - Discovery & Personalization
Uses LangChain + Ollama + FAISS Vector Search + PostgreSQL
"""

import os
import json
from typing import List, Dict, Any, Optional
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss

from langchain_community.llms import Ollama
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.tools import Tool
from langchain_core.prompts import PromptTemplate

from db__conn.session import get_db_session
from db__conn.repositories.product_repository import ProductRepository
from db__conn.repositories.interaction_repository import InteractionRepository
from db__conn.repositories.search_history_repository import SearchHistoryRepository
from prsnl_discount.prsnl_schema import UserInteraction
from datetime import datetime


class ProductCatalogAgent:
    """
    Agent 1: Product Catalog Discovery with Vector Search
    
    Features:
    - Semantic search using FAISS vector database
    - Product filtering by category and price
    - Natural language queries
    - PostgreSQL-backed data storage
    - Terminal display for testing
    """
    
    def __init__(self):
        # print("\n" + "="*60)
        # print("INITIALIZING PRODUCT CATALOG AGENT")
        # print("="*60)
        
        # # Initialize database session and repositories
        # print("\nConnecting to PostgreSQL database...")
        self.db = get_db_session()
        self.product_repo = ProductRepository(self.db)
        self.interaction_repo = InteractionRepository(self.db)
        self.search_history_repo = SearchHistoryRepository(self.db)
        
        # Load products from database
        #print("\nLoading products from database...")
        products = self.product_repo.get_all()
        if not products:
            #print("WARNING: No products found in database. Please run migrations and seed data.")
            self.products_df = pd.DataFrame()
            self.categories = set()
            self.tag_set = set()
            self.brands = set()
        else:
            #print(f"Loaded {len(products)} products")
            # Convert to DataFrame for compatibility with existing code
            self.products_df = pd.DataFrame([self.product_repo.to_dict(p) for p in products])
            
            # Precompute category set (lowercase) for routing category queries
            self.categories = set(self.products_df['category'].dropna().str.lower().unique())
            
            # Precompute tag set (lowercase) for tag-based filtering and intent expansion
            tag_set = set()
            for _, row in self.products_df.iterrows():
                if isinstance(row.get('tags'), list):
                    for t in row['tags']:
                        tag_set.add(t.strip().lower())
            self.tag_set = tag_set
            
            # Precompute brand set (lowercase) for brand filtering and intent extraction
            self.brands = set(self.products_df['brand'].dropna().str.lower().unique())
        
        # Initialize embedding model
        #print("\nLoading embedding model (Sentence Transformers)...")
        self.embedding_model = SentenceTransformer('paraphrase-MiniLM-L6-v2')
        #print("Embedding model ready")
        
        # Build vector index
        #print("\nBuilding FAISS vector index...")
        self._build_vector_index()
        #print("Vector index created")
        
        # Initialize Ollama LLM (local, free)
        #print("\nConnecting to Ollama LLM (local server)...")
        self.llm = Ollama(
            model="llama3.2",
            base_url="http://localhost:11434",
            temperature=0.1
        )
        #print("LLM connected")
        
        # Create agent with tools
        #print("\nSetting up agent tools...")
        self.agent = self._create_agent()
        #print("Agent ready with tools")
        
        #print("\n" + "="*60)
        #print("PRODUCT CATALOG AGENT INITIALIZED SUCCESSFULLY")
        #print("="*60 + "\n")
    
    def _build_vector_index(self):
        """Build FAISS vector index from product descriptions"""
        if self.products_df.empty:
            # Create empty index with default dimension
            dimension = 384  # Default for paraphrase-MiniLM-L6-v2
            self.index = faiss.IndexFlatIP(dimension)
            self.product_texts = []
            return
        
        texts = []
        for _, row in self.products_df.iterrows():
            brand = row.get('brand', '') or ''
            tags_str = '|'.join(row.get('tags', [])) if isinstance(row.get('tags'), list) else ''
            text = f"{brand} {row['name']} {row.get('description', '')} {tags_str}"
            texts.append(text)

        # Normalize embeddings so inner product approximates cosine similarity
        embeddings = self.embedding_model.encode(texts, normalize_embeddings=True)
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings.astype('float32'))
        self.product_texts = texts

    @staticmethod
    def _row_to_dict(row: pd.Series, score: Optional[float] = None) -> Dict[str, Any]:
        tags = row.get("tags", [])
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split("|") if t.strip()]
        elif not isinstance(tags, list):
            tags = []
        
        product = {
            "sku": str(row.get("sku")) if pd.notna(row.get("sku")) else None,
            "name": str(row.get("name", "")),
            "brand": str(row.get("brand", "")) if pd.notna(row.get("brand")) else None,
            "category": str(row.get("category", "")),
            "price": float(row.get("price", 0) or 0),
            "currency": "INR",
            "description": str(row.get("description", "")) if pd.notna(row.get("description")) else None,
            "tags": tags,
            "stock_quantity": int(row.get("stock_quantity", 0)) if pd.notna(row.get("stock_quantity")) else 0,
            "status": str(row.get("status", "")) if pd.notna(row.get("status")) else None,
            "last_sold": row.get("last_sold") if pd.notna(row.get("last_sold")) else None,
            "created_at": row.get("created_at") if pd.notna(row.get("created_at")) else None,
            "updated_at": row.get("updated_at") if pd.notna(row.get("updated_at")) else None,
        }
        if score is not None:
            product["score"] = float(score)
        return product

    def _log_search_and_interactions(self, user_id: Optional[int], query: str, results: List[Dict[str, Any]]):
        """Log search query to user_search_history and interactions for viewed products"""
        if not user_id:
            return  # Skip logging if no user context
        
        try:
            # Log search query to search history
            self.search_history_repo.record_search(user_id, query, actor="product_search")
            #print(f"✅ Logged search for user {user_id}: '{query}'")
            
            # Log 'view' interaction for each result (user viewed search results)
            for result in results[:3]:  # Log top 3 results
                product_id = result.get("sku")
                if product_id:
                    self.interaction_repo.create_interaction(
                        user_id=user_id,
                        product_id=str(product_id),
                        interaction_type="search_view",
                        actor="product_search"
                    )
        except Exception as e:
            pass
            #print(f"⚠️  Warning: Could not log search interaction: {str(e)}")

    def _semantic_search(self, query: str, top_k: int = 5, min_score: float = 0.5, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool 1: Semantic search in product catalog"""
        #print(f"\n[TOOL] Semantic Search: '{query}'")

        # If the query is a category name, route to category filter to return all items
        if isinstance(query, str) and query.strip().lower() in getattr(self, 'categories', set()):
          # print("Query looks like a category; routing to filter_by_category for full results")
            return self._filter_by_category(query.strip())

        # Expand intent to boost retrieval on vague queries (rule-based + LLM)
        rb = self._intent_expand(query)
        llm_intent = self._intent_extract_llm(query)
        boost_terms = []
        cats = set((rb.get('categories') or []) + (llm_intent.get('categories') or []))
        tags = set((rb.get('tags') or []) + (llm_intent.get('tags') or []))
        brands = set(llm_intent.get('brands') or [])
        if cats:
            boost_terms.extend(list(cats))
        if tags:
            boost_terms.extend(list(tags))
        if brands:
            boost_terms.extend(list(brands))
        boosted_query = query if not boost_terms else f"{query} {' '.join(boost_terms)}"

        query_embedding = self.embedding_model.encode([boosted_query], normalize_embeddings=True)
        similarities, indices = self.index.search(query_embedding.astype('float32'), top_k)

        # Guardrail: accept candidates that mention query tokens OR boost terms (synonyms)
        query_tokens = {tok for tok in query.lower().replace("-", " ").split() if tok}
        boost_tokens = {tok for tok in ' '.join(boost_terms).lower().split() if tok}
        all_tokens = query_tokens | boost_tokens  # Combine original query and synonyms
        
        def _matches_query_tokens(row) -> bool:
            if not all_tokens:
                return True
            candidate_text = " ".join([
                str(row.get('brand', '') or ''),
                str(row.get('name', '') or ''),
                str(row.get('description', '') or ''),
                str(row.get('category', '') or ''),
                "|".join(row.get('tags', [])) if isinstance(row.get('tags'), list) else str(row.get('tags', '') or '')
            ]).lower()
            # Accept if ANY token from query or synonyms matches
            return any(tok in candidate_text for tok in all_tokens)

        results: List[Dict[str, Any]] = []

        # Primary pass with strict threshold
        for idx, sim in zip(indices[0], similarities[0]):
            score = float(sim)
            if score < min_score:
                continue
            product = self.products_df.iloc[idx]
            if not _matches_query_tokens(product):
                continue
            results.append(self._row_to_dict(product, score))

        # Fallback pass: if results are too few, relax threshold to surface more options
        if len(results) < min(5, top_k) and len(indices[0]) > 0:
            relaxed_threshold = 0.2
            for idx, sim in zip(indices[0], similarities[0]):
                score = float(sim)
                if score < relaxed_threshold:
                    continue
                product = self.products_df.iloc[idx]
                if not _matches_query_tokens(product):
                    continue
                product_dict = self._row_to_dict(product, score)
                if not any(r.get("sku") == product_dict.get("sku") for r in results):
                    results.append(product_dict)
                if len(results) >= top_k:
                    break

        # Last resort: always return top hit if everything was filtered out
        if not results and len(indices[0]) > 0:
            idx = int(indices[0][0])
            score = float(similarities[0][0])
            product = self.products_df.iloc[idx]
            if not _matches_query_tokens(product):
                # If even the top hit doesn't match tokens, return empty to avoid junk
                return []
            results.append(self._row_to_dict(product, score))

        #print(f"Found {len(results)} products")
        #if results:
           # print("\nResults:")
            #for i, prod in enumerate(results, 1):
            #    print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log search interaction if user context available
        self._log_search_and_interactions(user_id, query, results)
        
        return results

    def _filter_by_category(self, category: str, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool 2: Filter products by category"""
        category = category.strip()
        #print(f"\n[TOOL] Filter by Category: '{category}'")

        filtered = self.products_df[
            self.products_df['category'].str.lower() == category.lower()
        ]

        # Return all products in the category (no artificial limit)
        results = [self._row_to_dict(row) for _, row in filtered.iterrows()]
        #print(f"Found {len(results)} products in category")
        #if results:
            #print("\nResults:")
            #for i, prod in enumerate(results, 1):
                #print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log interaction if user context available
        if user_id:
            try:
                self.search_history_repo.record_search(user_id, f"category:{category}", actor="category_filter")
            except Exception as e:
                pass
            #    print(f"⚠️  Warning: Could not log category filter: {str(e)}")
        
        return results

    def _filter_by_price(self, min_price: float, max_price: float, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool 3: Filter products by price range"""
        #print(f"\n[TOOL] Filter by Price: {min_price} - {max_price}")

        filtered = self.products_df[
            (self.products_df['price'] >= min_price) & 
            (self.products_df['price'] <= max_price)
        ]

        results = [self._row_to_dict(row) for _, row in filtered.head(10).iterrows()]
        #print(f"Found {len(results)} products in price range")
        #if results:
            #print("\nResults:")
            #for i, prod in enumerate(results, 1):
                #print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log interaction if user context available
        if user_id:
            try:
                self.search_history_repo.record_search(user_id, f"price:{min_price}-{max_price}", actor="price_filter")
            except Exception as e:
                pass
                #print(f"⚠️  Warning: Could not log price filter: {str(e)}")
        
        return results

    def _filter_by_brand(self, brand: str, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool: Filter products by brand"""
        #print(f"\n[TOOL] Filter by Brand: '{brand}'")
        brand_l = (brand or "").strip().lower()
        filtered = self.products_df[
            self.products_df['brand'].str.lower() == brand_l
        ]
        results = [self._row_to_dict(row) for _, row in filtered.iterrows()]
        #print(f"Found {len(results)} products for brand")
        #if results:
            #print("\nResults:")
            #for i, prod in enumerate(results, 1):
                #print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log interaction if user context available
        if user_id:
            try:
                self.search_history_repo.record_search(user_id, f"brand:{brand}", actor="brand_filter")
            except Exception as e:
                pass
                #print(f"⚠️  Warning: Could not log brand filter: {str(e)}")

        return results

    def _filter_by_tag(self, tag: str, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool: Filter products by tag"""
        tag = tag.strip()
        #print(f"\n[TOOL] Filter by Tag: '{tag}'")
        tag_l = tag.lower()
        results: List[Dict[str, Any]] = []
        for _, row in self.products_df.iterrows():
            tags = []
            if isinstance(row.get("tags"), str):
                tags = [t.strip().lower() for t in row["tags"].split("|") if t]
            if tag_l in tags:
                results.append(self._row_to_dict(row))
        #print(f"Found {len(results)} products with tag")
        #if results:
        #    print("\nResults:")
        #    for i, prod in enumerate(results, 1):
        #        print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log interaction if user context available
        if user_id:
            try:
                self.search_history_repo.record_search(user_id, f"tag:{tag}", actor="tag_filter")
            except Exception as e:
                pass
                #print(f"⚠️  Warning: Could not log tag filter: {str(e)}")

        return results

    def _intent_expand(self, query: str) -> Dict[str, Any]:
        """Expand vague user intent into candidate categories and tags."""
        q = (query or "").lower()
        tokens = {tok for tok in q.replace("/", " ").replace("-", " ").split() if tok}

        # Comprehensive synonym sets to help reasoning
        synonyms = {
            "footwear": {"shoe", "shoes", "sneaker", "sneakers", "boot", "boots", "sandal", "sandals", "sock", "socks", "feet", "foot", "footwear", "wear on feet", "wear on foot"},
            "bags": {"bag", "bags", "backpack", "backpacks", "handbag", "handbags", "purse", "purses", "luggage", "suitcase", "travel bag", "travel bags", "tote", "totes", "duffel", "messenger bag", "shoulder bag", "carry"},
            "clothing": {"trouser", "trousers", "pant", "pants", "jean", "jeans", "shirt", "tshirt", "t-shirt", "dress", "skirt", "apparel", "wear", "clothing", "clothes", "garment", "outfit"},
            "audio": {"headphone", "headphones", "earbud", "earbuds", "speaker", "speakers", "soundbar", "audio", "earphone", "earphones", "headset", "headsets", "music", "sound"},
            "computers": {"laptop", "laptops", "keyboard", "keyboards", "mouse", "mice", "pc", "computer", "computers", "desktop", "notebook", "chromebook"},
            "health": {"toothbrush", "dental", "fitness", "smartwatch", "health", "wellness", "medical", "hygiene", "care"},
            "network": {"router", "routers", "mesh", "wifi", "wi-fi", "modem", "modems", "network", "networking", "internet"},
            "kitchen": {"kitchen", "mixer", "mixers", "blender", "blenders", "cook", "cooking", "cookware", "utensil", "utensils", "appliance"},
            "electronics": {"electronic", "electronics", "gadget", "gadgets", "device", "devices", "tech", "technology"},
            "furniture": {"furniture", "chair", "chairs", "table", "tables", "desk", "desks", "sofa", "sofas", "couch", "bed", "beds"},
            "sports": {"sport", "sports", "fitness", "exercise", "workout", "gym", "athletic", "athletics"},
        }

        # Map synonym group names to likely dataset categories when available
        category_aliases = {
            "electronics": "electronics",
            "furniture": "furniture",
            "health": "health",
            "sports": "sports",
            "kitchen": "kitchen",
            "bags": "bags",
            "footwear": "footwear",
            "clothing": "clothing",
        }

        suggested_categories = set()
        suggested_tags = set()

        # Direct category matches
        for tok in tokens:
            if tok in self.categories:
                suggested_categories.add(tok)
            if tok in category_aliases and category_aliases[tok] in self.categories:
                suggested_categories.add(category_aliases[tok])

        # Synonym-derived suggestions
        for group, words in synonyms.items():
            if tokens & words:
                # If a matching category exists, suggest it
                if group in self.categories:
                    suggested_categories.add(group)
                # Add any tags present in the dataset that match words
                for w in words:
                    if w in self.tag_set:
                        suggested_tags.add(w)
                # Also add the group name itself as a potential tag
                if group in self.tag_set:
                    suggested_tags.add(group)

        return {
            "categories": sorted(suggested_categories),
            "tags": sorted(suggested_tags),
        }

    def _intent_extract_llm(self, query: str) -> Dict[str, Any]:
        """Use LLM to extract structured intent: categories, tags, brands, price_range.
        Returns a dict; fields may be empty lists/None on failure.
        """
        #print("\n[TOOL] Intent Extract (LLM)")
        schema_hint = (
            "Extract the user's shopping intent into JSON with keys: "
            "categories (array of strings), tags (array of strings), brands (array of strings), "
            "price_range (object with optional min and max numbers). Return ONLY JSON."
        )
        prompt = (
            f"{schema_hint}\nQuery: {query}\nJSON:"
        )
        try:
            raw = self.llm.invoke(prompt)
            text = raw if isinstance(raw, str) else str(raw)
            # Try direct JSON parse; if extra text, find first JSON object
            parsed = None
            try:
                parsed = json.loads(text)
            except Exception:
                import re
                m = re.search(r"\{[\s\S]*\}", text)
                if m:
                    parsed = json.loads(m.group(0))
            if not isinstance(parsed, dict):
                raise ValueError("LLM did not return dict JSON")
            # Normalize
            cats = [c.strip().lower() for c in (parsed.get('categories') or []) if isinstance(c, str)]
            tags = [t.strip().lower() for t in (parsed.get('tags') or []) if isinstance(t, str)]
            brands = [b.strip().lower() for b in (parsed.get('brands') or []) if isinstance(b, str)]
            pr = parsed.get('price_range') or {}
            min_p = pr.get('min')
            max_p = pr.get('max')
            return {
                'categories': cats,
                'tags': tags,
                'brands': brands,
                'price_range': {
                    'min': float(min_p) if isinstance(min_p, (int, float)) else None,
                    'max': float(max_p) if isinstance(max_p, (int, float)) else None,
                }
            }
        except Exception:
            return {'categories': [], 'tags': [], 'brands': [], 'price_range': {'min': None, 'max': None}}

    def _multi_filter(self, criteria_json: str, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Tool: Filter by multiple criteria. Input is a JSON string with optional keys:
        {category: string, tags: [string], brand: string, min_price: number, max_price: number}
        Returns matching products.
        """
        #print("\n[TOOL] Multi Filter")
        try:
            crit = json.loads(criteria_json)
        except Exception:
            #print("Invalid JSON criteria; returning empty list")
            return []
        df = self.products_df.copy()
        # Category
        cat = (crit.get('category') or '').strip().lower()
        if cat:
            df = df[df['category'].str.lower() == cat]
        # Brand
        brand = (crit.get('brand') or '').strip().lower()
        if brand:
            df = df[df['brand'].str.lower() == brand]
        # Price
        min_p = crit.get('min_price')
        max_p = crit.get('max_price')
        if isinstance(min_p, (int, float)):
            df = df[df['price'] >= float(min_p)]
        if isinstance(max_p, (int, float)):
            df = df[df['price'] <= float(max_p)]
        # Tags (any-of)
        tags = crit.get('tags') or []
        tags_l = [t.strip().lower() for t in tags if isinstance(t, str)]
        if tags_l:
            rows = []
            for _, row in df.iterrows():
                row_tags = []
                if isinstance(row.get('tags'), str):
                    row_tags = [t.strip().lower() for t in row['tags'].split('|') if t]
                if any(t in row_tags for t in tags_l):
                    rows.append(row)
            df = pd.DataFrame(rows)
        results = [self._row_to_dict(row) for _, row in df.iterrows()]
        #print(f"Found {len(results)} products for criteria")
        # if results:
        #     print("\nResults:")
        #     for i, prod in enumerate(results, 1):
        #         print(f"\n{i}. {json.dumps(prod, indent=2)}")
        
        # Log interaction if user context available
        if user_id:
            try:
                criteria_str = json.dumps(crit, default=str)
                self.search_history_repo.record_search(user_id, f"multi_filter:{criteria_str}", actor="multi_filter")
            except Exception as e:
                pass    
                #print(f"⚠️  Warning: Could not log multi filter: {str(e)}")
        
        return results

    def _get_product_details(self, sku: str) -> Dict[str, Any] | str:
        """Tool 4: Get detailed information about a product"""
        sku_norm = (sku or "").strip()
        #print(f"\n[TOOL] Get Product Details: SKU {sku_norm}")

        # Compare using string representation to support numeric and alphanumeric SKUs
        df = self.products_df
        product = df[df['sku'].astype(str).str.lower() == sku_norm.lower()]

        if product.empty:
            return f"Product {sku_norm} not found"

        result = self._row_to_dict(product.iloc[0])
        #print(f"Retrieved details for {result['name']}")
        #print(f"\n{json.dumps(result, indent=2)}")
        return result

    def _list_all_products(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Tool 5: List all products with limit"""
        #print(f"\n[TOOL] List All Products (limit: {limit})")

        results = [self._row_to_dict(row) for _, row in self.products_df.head(limit).iterrows()]
        #print(f"Listing {len(results)} products")
        # if results:
        #     #print("\nResults:")
        #     for i, prod in enumerate(results, 1):
        #         print(f"\n{i}. {json.dumps(prod, indent=2)}")
        return results
    
    def _create_agent(self):
        """Create LangChain agent with tools"""
        
        # Define tools
        tools = [
            Tool(
                name="semantic_search",
                func=lambda q: self._semantic_search(q),
                description=(
                    "Search products using natural language. Prices are in INR. "
                    "Use this for descriptive queries (e.g., 'wireless headphones'). "
                    "If the user asks for a category like 'Electronics', prefer 'filter_by_category'."
                )
            ),
            Tool(
                name="intent_expand",
                func=self._intent_expand,
                description=(
                    "Expand vague queries into candidate categories and tags. "
                    "Input: user query. Returns: {categories:[], tags:[]}. "
                    "Use this first for abstract requests (e.g., 'something to wear on feet')."
                )
            ),
            Tool(
                name="intent_extract_llm",
                func=self._intent_extract_llm,
                description=(
                    "LLM-based intent extraction. Input: user query. Returns JSON {categories, tags, brands, price_range}. "
                    "Prefer this for novel or complex requests; then use filter or multi_filter."
                )
            ),
            Tool(
                name="filter_by_category",
                func=self._filter_by_category,
                description=(
                    "Filter products by category. Input: category name (e.g., 'Electronics', 'Furniture'). "
                    "Use this when the user explicitly asks for a category; returns ALL items in that category."
                )
            ),
            Tool(
                name="filter_by_tag",
                func=self._filter_by_tag,
                description=(
                    "Filter products by tag. Input: tag name (e.g., 'headphones'). "
                    "Use this when the user intent maps to a tag rather than a category."
                )
            ),
            Tool(
                name="filter_by_brand",
                func=self._filter_by_brand,
                description=(
                    "Filter products by brand. Input: brand name (e.g., 'Sony'). Returns all products from that brand."
                )
            ),
            Tool(
                name="multi_filter",
                func=self._multi_filter,
                description=(
                    "Filter by multiple criteria in one call. Input: JSON with keys: category, tags[], brand, min_price, max_price. Returns matching products."
                )
            ),
            Tool(
                name="filter_by_price",
                func=lambda range_str: self._filter_by_price(*[float(x.strip().strip("'\"")) for x in range_str.split(',')]),
                description="Filter by price range in INR. Input: 'min,max' (e.g., '1000,5000'). Returns: products in price range."
            ),
            Tool(
                name="get_product_details",
                func=self._get_product_details,
                description="Get detailed info about a specific product. Prices are in INR. Input: product SKU (e.g., 'P001'). Returns: full product details."
            ),
            Tool(
                name="list_all_products",
                func=lambda limit: self._list_all_products(int(limit)),
                description="List all products. Input: number of products to show. Returns: list of products."
            )
        ]
        
        # Create prompt template - Explicit format for Ollama
        template = """You are a helpful e-commerce product discovery assistant.
    All prices are in INR (Rs). Never use $.
    Guidance: For vague or novel requests, first use 'intent_extract_llm' to get categories/tags/brands/price_range, optionally cross-check with 'intent_expand'. Then choose 'filter_by_category', 'filter_by_tag', 'filter_by_brand', or 'multi_filter'. Use 'semantic_search' for descriptive queries (e.g., 'wireless headphones').

Available tools:
{tools}

CRITICAL RULES:
1. Action must be ONLY the tool name, nothing else
2. Action Input must be on the next line with just the input value
3. Do NOT include parentheses or parameters in Action line

CORRECT FORMAT:
Question: user's question
Thought: what should I do
Action: semantic_search
Action Input: wireless headphones
Observation: [tool result]
Thought: I have the answer
Final Answer: response to user

WRONG FORMAT (DO NOT DO THIS):
Action: semantic_search(q="electronics")  WRONG
Action: semantic_search("electronics")     WRONG

RIGHT FORMAT:
Action: semantic_search                    CORRECT
Action Input: electronics                  CORRECT

Example for intent reasoning:
Question: I need something to wear on feet
Thought: expand intent to find categories/tags
Action: intent_extract_llm
Action Input: I need something to wear on feet
Observation: {{"categories": [], "tags": ["shoes","socks"], "brands": [], "price_range": {{}}}}
Thought: user intent maps to tags
Action: filter_by_tag
Action Input: shoes

Example for multi-criteria reasoning:
Question: show Sony headphones under 10000 in electronics
Thought: extract structured intent
Action: intent_extract_llm
Action Input: show Sony headphones under 10000 in electronics
Observation: {{"categories":["electronics"], "tags":["headphones"], "brands":["sony"], "price_range":{{"max":10000}}}}
Thought: apply combined filters
Action: multi_filter
Action Input: {{"category":"Electronics","brand":"Sony","tags":["headphones"],"max_price":10000}}

Example for category query:
Question: show electronics
Thought: user is asking for a category list
Action: filter_by_category
Action Input: Electronics

Available tool names: {tool_names}

Begin!

Question: {input}
{agent_scratchpad}"""
        
        prompt = PromptTemplate(
            template=template,
            input_variables=["input", "agent_scratchpad", "tools", "tool_names"]
        )
        
        # Create agent
        agent = create_react_agent(
            llm=self.llm,
            tools=tools,
            prompt=prompt
        )
        
        # Create executor with better error handling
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
            # Run agent
            response = self.agent.invoke({"input": user_query})
            
            # print("\n" + "="*60)
            # print("AGENT RESPONSE:")
            # print("="*60)
            # print(response['output'])
            # print("="*60 + "\n")
            
            return response['output']
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            #print(error_msg)
            return error_msg


def main():
    """
    Simple terminal test for Product Catalog Agent
    """
    # print("\n" + "="*20)
    # print("E-COMMERCE PRODUCT CATALOG AGENT - TERMINAL TEST")
    # print("="*20 + "\n")
    
    # Initialize agent
    agent = ProductCatalogAgent()
    
    # Test queries
    test_queries = [
        "Find me wireless headphones",
        "Show me products under 5000 rupees",
        "What electronics do you have?",
        "Tell me about product P001"
    ]
    
    #print("\nRunning test queries...\n")
    
    for i, query in enumerate(test_queries, 1):
        # print(f"\n{'='*60}")
        # print(f"TEST {i}/{len(test_queries)}")
        # print(f"{'='*60}")
        
        agent.query(query)
        
        if i < len(test_queries):
            input("\n  Press Enter to continue to next test...")
    
    # print("\n" + "="*60)
    # print("ALL TESTS COMPLETED")
    # print("="*60 + "\n")


if __name__ == "__main__":
    main()
