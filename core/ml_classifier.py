import os
import joblib
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
import logging

from core.schemas import NormalizedTransaction, PrimaryCategory, TaxEligibility

logger = logging.getLogger(__name__)

class MLClassifier:
    def __init__(self, model_dir="data"):
        self.model_path = os.path.join(model_dir, "classifier_model.pkl")
        self.pipeline_cat = None
        self.pipeline_subcat = None
        self.pipeline_tax = None

    def train(self, transactions: List[Dict[str, Any]], labels: List[Dict[str, str]]):
        """
        Train the model on historical data.
        transactions: List of dicts representing NormalizedTransactions
        labels: List of dicts with 'category', 'subcategory', 'tax_eligibility'
        """
        texts = [f"{t.get('merchant', '')} {t.get('description', '')}" for t in transactions]
        
        y_cat = [l.get('category', PrimaryCategory.Unknown.value) for l in labels]
        y_subcat = [l.get('subcategory', 'Unknown') for l in labels]
        y_tax = [l.get('tax_eligibility', TaxEligibility.needs_review.value) for l in labels]
        
        self.pipeline_cat = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
        
        self.pipeline_subcat = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
        
        self.pipeline_tax = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, ngram_range=(1, 2))),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
        
        logger.info("Training PrimaryCategory model...")
        self.pipeline_cat.fit(texts, y_cat)
        logger.info("Training Subcategory model...")
        self.pipeline_subcat.fit(texts, y_subcat)
        logger.info("Training TaxEligibility model...")
        self.pipeline_tax.fit(texts, y_tax)
        
        self.save()

    def save(self):
        joblib.dump({
            'cat': self.pipeline_cat,
            'subcat': self.pipeline_subcat,
            'tax': self.pipeline_tax
        }, self.model_path)
        logger.info(f"Model saved to {self.model_path}")

    def load(self) -> bool:
        if not os.path.exists(self.model_path):
            return False
        try:
            models = joblib.load(self.model_path)
            self.pipeline_cat = models['cat']
            self.pipeline_subcat = models['subcat']
            self.pipeline_tax = models['tax']
            return True
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            return False

    def predict(self, transactions: List[NormalizedTransaction]) -> List[Dict[str, Any]]:
        if not self.pipeline_cat:
            if not self.load():
                raise ValueError("ML Model not loaded and no trained model found on disk.")
                
        texts = [f"{t.merchant} {t.description}" for t in transactions]
        
        preds_cat = self.pipeline_cat.predict(texts)
        probs_cat = self.pipeline_cat.predict_proba(texts)
        
        preds_subcat = self.pipeline_subcat.predict(texts)
        preds_tax = self.pipeline_tax.predict(texts)
        
        results = []
        for i, txn in enumerate(transactions):
            confidence = max(probs_cat[i]) if len(probs_cat[i]) > 0 else 0.5
            
            results.append({
                "category": preds_cat[i],
                "subcategory": preds_subcat[i],
                "tax_eligibility": preds_tax[i],
                "confidence": confidence
            })
            
        return results

ml_classifier = MLClassifier()
