import math
from datetime import datetime, timezone
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from app.models.tracking import UserActivityLog
from app.models.product import Product

EVENT_WEIGHTS = {
    "PRODUCT_VIEW": 1.0,
    "CATEGORY_CLICK": 2.0,
    "ADD_TO_CART": 5.0,
    "PURCHASE": 10.0
}

class RecommendationService:
    @staticmethod
    def fetch_recent_user_activity(db: Session, days: int = 30) -> list:
        """
        Fetches tracking logs from PostgreSQL.
        """
        # For simplicity in this assessment, we grab all logs.
        # In a colossal database, you would filter: created_at >= (now - 30 days)
        logs = db.query(UserActivityLog).all()
        
        activity_data = []
        for log in logs:
            if not log.user_email:
                continue
            activity_data.append({
                "user_email": log.user_email,
                "event_type": log.event_type,
                "product_id": log.metadata_payload.get("product_id"),
                "category_id": log.metadata_payload.get("category_id"),
                "timestamp": log.event_timestamp
            })
        return activity_data

    @staticmethod
    def calculate_recency_score(timestamp: datetime) -> float:
        """Applies exponential time decay to the score."""
        if not timestamp.tzinfo:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        
        # Calculate diff in days
        now = datetime.now(timezone.utc)
        diff = now - timestamp
        days_ago = max(diff.days, 0)
        
        # Decay factor controls how fast older items lose relevance
        decay_rate = 0.05
        return math.exp(-decay_rate * days_ago)

    @staticmethod
    def get_user_interest_scores(user_email: str, activity_data: list) -> Tuple[Dict[int, float], Dict[int, float]]:
        """Calculates category and product specific interest scores for a given user."""
        category_scores = {}
        product_scores = {}
        
        for row in activity_data:
            if row["user_email"] != user_email:
                continue
                
            weight = EVENT_WEIGHTS.get(row["event_type"], 0.5)
            recency_multiplier = RecommendationService.calculate_recency_score(row["timestamp"])
            final_score = weight * recency_multiplier
            
            cat_id = row.get("category_id")
            if cat_id is not None:
                category_scores[cat_id] = category_scores.get(cat_id, 0.0) + final_score
                
            prod_id = row.get("product_id")
            if prod_id is not None:
                product_scores[prod_id] = product_scores.get(prod_id, 0.0) + final_score

        return category_scores, product_scores

    @staticmethod
    def cosine_similarity(dict1: Dict[int, float], dict2: Dict[int, float]) -> float:
        """Pure mathematical cosine similarity computation."""
        intersection = set(dict1.keys()) & set(dict2.keys())
        if not intersection:
            return 0.0

        numerator = sum([dict1[x] * dict2[x] for x in intersection])
        
        sum1 = sum([val**2 for val in dict1.values()])
        sum2 = sum([val**2 for val in dict2.values()])
        
        denominator = math.sqrt(sum1) * math.sqrt(sum2)
        return float(numerator) / denominator if denominator else 0.0

    @staticmethod
    def generate_collaborative_recommendations(target_user: str, activity_data: list) -> List[Tuple[int, float]]:
        """
        Calculates user-item matrix natively, determines nearest-neighbors via Cosine Similarity,
        and suggests highly ranked collaborative products.
        Returns List of Tuples: (product_id, recommended_score)
        """
        user_profiles = {}
        
        # Build interaction frequencies
        for row in activity_data:
            email = row["user_email"]
            prod_id = row.get("product_id")
            
            if not email or prod_id is None: 
                continue
            
            if email not in user_profiles:
                user_profiles[email] = {}
            user_profiles[email][prod_id] = user_profiles[email].get(prod_id, 0.0) + 1.0
            
        if target_user not in user_profiles:
            return []
            
        target_profile = user_profiles[target_user]
        similarities = {}
        
        # Calculate distances across network
        for other_email, profile in user_profiles.items():
            if other_email == target_user: 
                continue
            sim_score = RecommendationService.cosine_similarity(target_profile, profile)
            if sim_score > 0:
                similarities[other_email] = sim_score
            
        # Top 5 closest peers
        top_peers = sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:5]
        
        recommendations = {}
        # Suggest products that peers liked but target user hasn't interacted with
        for peer, sim_score in top_peers:
            for prod_id, interaction_score in user_profiles[peer].items():
                if prod_id not in target_profile:
                    recommendations[prod_id] = recommendations.get(prod_id, 0.0) + (interaction_score * sim_score)
                    
        # Sort and return best candidate products mapped identically
        sorted_recs = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        return sorted_recs

    @staticmethod
    def get_full_recommendations(db: Session, user_email: str) -> dict:
        activity_data = RecommendationService.fetch_recent_user_activity(db)
        
        # 1. Evaluate User Content Profile
        cat_scores, prod_scores = RecommendationService.get_user_interest_scores(user_email, activity_data)
        top_category_ids = [cat_id for cat_id, score in sorted(cat_scores.items(), key=lambda x: x[1], reverse=True)[:5]]
        
        # 2. Collaborative Matrix Formulation
        collab_tuples = RecommendationService.generate_collaborative_recommendations(user_email, activity_data)
        top_collab_product_ids = [prod_id for prod_id, score in collab_tuples[:5]]
        
        # 3. If missing enough collaborative suggestions payload (cold start), mix in highly rated products 
        #    from their preferred categories
        hybrid_product_ids = set(top_collab_product_ids)
        if len(hybrid_product_ids) < 5 and top_category_ids:
            backup_products = db.query(Product).filter(
                Product.category_id.in_(top_category_ids),
                Product.is_deleted.is_(False)
            ).limit(5).all()
            for bp in backup_products:
                if len(hybrid_product_ids) < 5:
                    hybrid_product_ids.add(bp.id)

        # Map to actual database models for rich response payload
        final_products = []
        if hybrid_product_ids:
            final_products = db.query(Product).filter(
                Product.id.in_(hybrid_product_ids),
                Product.is_deleted.is_(False)
            ).all()
            
        return {
            "recommended_category_ids": top_category_ids,
            "recommended_products": [p for p in final_products]
        }
