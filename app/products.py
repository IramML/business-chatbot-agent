from typing import List, Dict, Any
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from sqlalchemy import text
from app.database import get_session

class ProductSearchInput(BaseModel):
    query: str = Field(description="Search term for products (name, category, or description)")

class ProductSearchTool(BaseTool):
    name: str = "ProductSearchTool"
    description: str = "Search for products by name, category, or description. Returns product details including price, stock, and availability."
    args_schema: type = ProductSearchInput
    
    def _run(self, query: str) -> str:
        try:
            with get_session() as session:
                # Extract key product terms from query
                key_terms = []
                query_lower = query.lower()
                
                # Common product keywords
                product_keywords = [
                    'coffee', 'mug', 'cookies', 'shirt', 'gift', 'card',
                    'beverage', 'accessories', 'snacks', 'merch'
                ]
                
                # Find relevant keywords in the query
                for keyword in product_keywords:
                    if keyword in query_lower:
                        key_terms.append(keyword)
                
                # If no keywords found, use the whole query but simplified
                if not key_terms:
                    # Remove common words and use remaining
                    common_words = ['the', 'a', 'an', 'some', 'two', 'three', 'specialty', 'speciality', 'please', 'like', 'want', 'need']
                    words = query_lower.split()
                    key_terms = [word for word in words if word not in common_words and len(word) > 2]
                
                # If still nothing, use original query
                if not key_terms:
                    key_terms = [query]
                
                # Search with each key term
                all_results = []
                for term in key_terms:
                    results = session.execute(
                        text("""
                            SELECT DISTINCT id, name, description, category, price, stock, image_url 
                            FROM products 
                            WHERE (name LIKE :query OR category LIKE :query OR description LIKE :query)
                            AND stock > 0
                            ORDER BY name
                        """),
                        {"query": f"%{term}%"}
                    ).fetchall()
                    all_results.extend(results)
                
                # Remove duplicates while preserving order
                seen_ids = set()
                unique_results = []
                for result in all_results:
                    if result.id not in seen_ids:
                        unique_results.append(result)
                        seen_ids.add(result.id)
                
                if not unique_results:
                    return f"No products found matching '{query}'. Available categories: Beverages, Accessories, Snacks, Merch, Gift cards."
                
                result_text = f"Found {len(unique_results)} product(s):\n\n"
                for product in unique_results:
                    result_text += f"• {product.name} - ${product.price:.2f}\n"
                    result_text += f"  Category: {product.category}\n"
                    result_text += f"  Stock: {product.stock} units\n"
                    result_text += f"  Description: {product.description}\n\n"
                
                return result_text
                
        except Exception as e:
            return f"Error searching products: {e}"

def get_all_product_tools() -> List[BaseTool]:
    return [ProductSearchTool()]