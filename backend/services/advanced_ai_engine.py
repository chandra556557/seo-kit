import numpy as np
import pandas as pd
import json
import pickle
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
import sqlite3
import logging
from utils.database import get_db_connection
from utils.validation import validate_seo_data, ValidationError

# Advanced ML imports
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, VotingRegressor
from sklearn.neural_network import MLPRegressor, MLPClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report, r2_score
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA, LatentDirichletAllocation
from sklearn.pipeline import Pipeline
import joblib

# Deep Learning imports (optional - requires tensorflow/pytorch)
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, Model
    from tensorflow.keras.layers import Dense, LSTM, Embedding, Dropout, BatchNormalization
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    DEEP_LEARNING_AVAILABLE = True
except ImportError:
    DEEP_LEARNING_AVAILABLE = False
    print("TensorFlow not available. Deep learning features will be disabled.")

# NLP imports
try:
    import nltk
    from nltk.sentiment import SentimentIntensityAnalyzer
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.stem import WordNetLemmatizer
    import textstat
    NLP_AVAILABLE = True
    
    # Download required NLTK data
    try:
        nltk.data.find('tokenizers/punkt')
        nltk.data.find('corpora/stopwords')
        nltk.data.find('corpora/wordnet')
        nltk.data.find('vader_lexicon')
    except LookupError:
        nltk.download('punkt')
        nltk.download('stopwords')
        nltk.download('wordnet')
        nltk.download('vader_lexicon')
        
except ImportError:
    NLP_AVAILABLE = False
    print("NLTK not available. NLP features will be disabled.")

logger = logging.getLogger(__name__)

class AdvancedAIEngineService:
    """
    Advanced AI Engine Service for SEO with Neural Networks, Deep Learning, and NLP
    """
    
    def __init__(self, db_path: str = "seo_ai_database.db"):
        self.db_path = db_path
        self.models_dir = "ai_models"
        self.data_dir = "ai_data"
        
        # Create directories
        os.makedirs(self.models_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize models
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.deep_models = {}
        
        # Initialize NLP components
        if NLP_AVAILABLE:
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
        
        # Initialize feature engineering
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.lda_model = LatentDirichletAllocation(n_components=10, random_state=42)
        
        logger.info("Advanced AI Engine Service initialized successfully")
    
    def train_neural_network_ranking_model(self) -> bool:
        """Train a neural network model for keyword ranking prediction"""
        try:
            # Get training data
            with get_db_connection(self.db_path) as conn:
                df = pd.read_sql_query('''
                    SELECT search_volume, difficulty, cpc, organic_traffic, 
                           conversion_rate, ranking_position, keyword, domain
                    FROM keyword_performance 
                    WHERE ranking_position IS NOT NULL
                ''', conn)
            
            if len(df) < 50:
                logger.warning("Insufficient data for neural network training")
                return False
            
            # Feature engineering
            features = ['search_volume', 'difficulty', 'cpc', 'organic_traffic', 'conversion_rate']
            X = df[features].fillna(0)
            y = df['ranking_position']
            
            # Add text features
            if 'keyword' in df.columns:
                keyword_features = self._extract_keyword_features(df['keyword'].tolist())
                X = pd.concat([X, keyword_features], axis=1)
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42
            )
            
            # Create neural network model
            model = MLPRegressor(
                hidden_layer_sizes=(100, 50, 25),
                activation='relu',
                solver='adam',
                alpha=0.001,
                batch_size='auto',
                learning_rate='adaptive',
                max_iter=1000,
                random_state=42,
                early_stopping=True,
                validation_fraction=0.1
            )
            
            # Train model
            model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Save model and scaler
            model_path = os.path.join(self.models_dir, 'neural_ranking_model.pkl')
            scaler_path = os.path.join(self.models_dir, 'neural_ranking_scaler.pkl')
            
            joblib.dump(model, model_path)
            joblib.dump(scaler, scaler_path)
            
            self.models['neural_ranking'] = model
            self.scalers['neural_ranking'] = scaler
            
            logger.info(f"Neural network ranking model trained successfully. MSE: {mse:.4f}, R²: {r2:.4f}")
            return True
            
        except Exception as e:
            logger.error(f"Error training neural network ranking model: {str(e)}")
            return False
    
    def train_deep_learning_content_model(self) -> bool:
        """Train a deep learning model for content optimization using TensorFlow"""
        if not DEEP_LEARNING_AVAILABLE:
            logger.warning("TensorFlow not available. Skipping deep learning model training.")
            return False
        
        try:
            # Get training data
            with get_db_connection(self.db_path) as conn:
                df = pd.read_sql_query('''
                    SELECT content_score, word_count, keyword_density, 
                           title_optimization, h1_optimization, meta_optimization,
                           internal_links, external_links, page_speed, mobile_friendly,
                           actual_ranking_change, url, target_keyword
                    FROM content_optimization 
                    WHERE actual_ranking_change IS NOT NULL
                ''', conn)
            
            if len(df) < 100:
                logger.warning("Insufficient data for deep learning model training")
                return False
            
            # Feature engineering
            numeric_features = ['content_score', 'word_count', 'keyword_density', 
                              'internal_links', 'external_links', 'page_speed']
            boolean_features = ['title_optimization', 'h1_optimization', 
                              'meta_optimization', 'mobile_friendly']
            
            X_numeric = df[numeric_features].fillna(0)
            X_boolean = df[boolean_features].astype(int)
            X = pd.concat([X_numeric, X_boolean], axis=1)
            
            # Add text features if available
            if 'target_keyword' in df.columns:
                text_features = self._extract_text_features_deep(df['target_keyword'].tolist())
                X = pd.concat([X, text_features], axis=1)
            
            y = df['actual_ranking_change']
            
            # Scale features
            scaler = MinMaxScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42
            )
            
            # Create deep learning model
            model = Sequential([
                Dense(128, activation='relu', input_shape=(X_scaled.shape[1],)),
                BatchNormalization(),
                Dropout(0.3),
                Dense(64, activation='relu'),
                BatchNormalization(),
                Dropout(0.2),
                Dense(32, activation='relu'),
                Dropout(0.1),
                Dense(1, activation='linear')
            ])
            
            # Compile model
            model.compile(
                optimizer=Adam(learning_rate=0.001),
                loss='mse',
                metrics=['mae']
            )
            
            # Callbacks
            early_stopping = EarlyStopping(
                monitor='val_loss',
                patience=20,
                restore_best_weights=True
            )
            
            reduce_lr = ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.2,
                patience=10,
                min_lr=0.0001
            )
            
            # Train model
            history = model.fit(
                X_train, y_train,
                epochs=100,
                batch_size=32,
                validation_split=0.2,
                callbacks=[early_stopping, reduce_lr],
                verbose=0
            )
            
            # Evaluate model
            y_pred = model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Save model and scaler
            model_path = os.path.join(self.models_dir, 'deep_content_model.h5')
            scaler_path = os.path.join(self.models_dir, 'deep_content_scaler.pkl')
            
            model.save(model_path)
            joblib.dump(scaler, scaler_path)
            
            self.deep_models['content_optimization'] = model
            self.scalers['deep_content'] = scaler
            
            logger.info(f"Deep learning content model trained successfully. MSE: {mse:.4f}, R²: {r2:.4f}")
            return True
            
        except Exception as e:
            logger.error(f"Error training deep learning content model: {str(e)}")
            return False
    
    def train_ensemble_model(self) -> bool:
        """Train an ensemble model combining multiple algorithms"""
        try:
            # Get training data
            with get_db_connection(self.db_path) as conn:
                df = pd.read_sql_query('''
                    SELECT search_volume, difficulty, cpc, organic_traffic, 
                           conversion_rate, ranking_position
                    FROM keyword_performance 
                    WHERE ranking_position IS NOT NULL
                ''', conn)
            
            if len(df) < 50:
                logger.warning("Insufficient data for ensemble model training")
                return False
            
            # Prepare features
            features = ['search_volume', 'difficulty', 'cpc', 'organic_traffic', 'conversion_rate']
            X = df[features].fillna(0)
            y = df['ranking_position']
            
            # Scale features
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42
            )
            
            # Create ensemble model
            rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
            gb_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
            nn_model = MLPRegressor(hidden_layer_sizes=(50, 25), random_state=42, max_iter=500)
            
            ensemble_model = VotingRegressor([
                ('random_forest', rf_model),
                ('gradient_boosting', gb_model),
                ('neural_network', nn_model)
            ])
            
            # Train ensemble model
            ensemble_model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = ensemble_model.predict(X_test)
            mse = mean_squared_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Save model and scaler
            model_path = os.path.join(self.models_dir, 'ensemble_ranking_model.pkl')
            scaler_path = os.path.join(self.models_dir, 'ensemble_ranking_scaler.pkl')
            
            joblib.dump(ensemble_model, model_path)
            joblib.dump(scaler, scaler_path)
            
            self.models['ensemble_ranking'] = ensemble_model
            self.scalers['ensemble_ranking'] = scaler
            
            logger.info(f"Ensemble ranking model trained successfully. MSE: {mse:.4f}, R²: {r2:.4f}")
            return True
            
        except Exception as e:
            logger.error(f"Error training ensemble model: {str(e)}")
            return False
    
    def analyze_content_with_nlp(self, content: str, target_keyword: str = None) -> Dict[str, Any]:
        """Advanced NLP analysis of content"""
        if not NLP_AVAILABLE:
            return {"error": "NLP features not available"}
        
        try:
            analysis = {}
            
            # Basic text statistics
            analysis['text_stats'] = {
                'word_count': len(content.split()),
                'sentence_count': len(sent_tokenize(content)),
                'paragraph_count': len(content.split('\n\n')),
                'avg_sentence_length': len(content.split()) / max(len(sent_tokenize(content)), 1)
            }
            
            # Readability analysis
            analysis['readability'] = {
                'flesch_reading_ease': textstat.flesch_reading_ease(content),
                'flesch_kincaid_grade': textstat.flesch_kincaid_grade(content),
                'automated_readability_index': textstat.automated_readability_index(content),
                'coleman_liau_index': textstat.coleman_liau_index(content)
            }
            
            # Sentiment analysis
            sentiment_scores = self.sentiment_analyzer.polarity_scores(content)
            analysis['sentiment'] = {
                'compound': sentiment_scores['compound'],
                'positive': sentiment_scores['pos'],
                'negative': sentiment_scores['neg'],
                'neutral': sentiment_scores['neu']
            }
            
            # Keyword analysis
            if target_keyword:
                keyword_lower = target_keyword.lower()
                content_lower = content.lower()
                keyword_count = content_lower.count(keyword_lower)
                keyword_density = (keyword_count / len(content.split())) * 100
                
                analysis['keyword_analysis'] = {
                    'keyword_count': keyword_count,
                    'keyword_density': keyword_density,
                    'keyword_in_first_paragraph': keyword_lower in content_lower[:200],
                    'keyword_in_last_paragraph': keyword_lower in content_lower[-200:]
                }
            
            # Topic modeling (simplified)
            tokens = word_tokenize(content.lower())
            tokens = [self.lemmatizer.lemmatize(token) for token in tokens 
                     if token.isalpha() and token not in self.stop_words]
            
            # Extract key phrases
            from collections import Counter
            bigrams = [f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens)-1)]
            analysis['key_phrases'] = dict(Counter(bigrams).most_common(10))
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in NLP content analysis: {str(e)}")
            return {"error": str(e)}
    
    def predict_with_ensemble(self, data: Dict[str, Any], model_type: str = 'ranking') -> Dict[str, Any]:
        """Make predictions using ensemble models"""
        try:
            if model_type == 'ranking' and 'ensemble_ranking' in self.models:
                model = self.models['ensemble_ranking']
                scaler = self.scalers['ensemble_ranking']
                
                # Prepare features
                features = [
                    data.get('search_volume', 0),
                    data.get('difficulty', 0),
                    data.get('cpc', 0),
                    data.get('organic_traffic', 0),
                    data.get('conversion_rate', 0)
                ]
                
                # Scale and predict
                features_scaled = scaler.transform([features])
                prediction = model.predict(features_scaled)[0]
                
                # Calculate confidence based on model variance
                individual_predictions = []
                for name, estimator in model.named_estimators_.items():
                    pred = estimator.predict(features_scaled)[0]
                    individual_predictions.append(pred)
                
                confidence = max(0, min(95, 100 - (np.std(individual_predictions) * 10)))
                
                return {
                    'predicted_ranking': round(prediction),
                    'confidence': round(confidence, 1),
                    'model_type': 'ensemble',
                    'individual_predictions': {
                        name: round(pred) for name, pred in 
                        zip(model.named_estimators_.keys(), individual_predictions)
                    }
                }
            
            return {"error": f"Model {model_type} not available"}
            
        except Exception as e:
            logger.error(f"Error in ensemble prediction: {str(e)}")
            return {"error": str(e)}
    
    def _extract_keyword_features(self, keywords: List[str]) -> pd.DataFrame:
        """Extract features from keywords"""
        features = []
        for keyword in keywords:
            features.append({
                'keyword_length': len(keyword),
                'word_count': len(keyword.split()),
                'has_numbers': any(char.isdigit() for char in keyword),
                'has_special_chars': any(not char.isalnum() and not char.isspace() for char in keyword)
            })
        return pd.DataFrame(features)
    
    def _extract_text_features_deep(self, texts: List[str]) -> pd.DataFrame:
        """Extract text features for deep learning models"""
        features = []
        for text in texts:
            if pd.isna(text):
                text = ""
            features.append({
                'text_length': len(str(text)),
                'word_count': len(str(text).split()),
                'avg_word_length': np.mean([len(word) for word in str(text).split()]) if str(text).split() else 0,
                'uppercase_ratio': sum(1 for c in str(text) if c.isupper()) / max(len(str(text)), 1)
            })
        return pd.DataFrame(features)
    
    def get_advanced_model_performance(self) -> Dict[str, Any]:
        """Get performance metrics for all advanced models"""
        performance = {
            'available_models': list(self.models.keys()),
            'deep_learning_available': DEEP_LEARNING_AVAILABLE,
            'nlp_available': NLP_AVAILABLE,
            'model_details': {}
        }
        
        for model_name in self.models.keys():
            try:
                model_path = os.path.join(self.models_dir, f'{model_name}_model.pkl')
                if os.path.exists(model_path):
                    model_stats = os.stat(model_path)
                    performance['model_details'][model_name] = {
                        'last_trained': datetime.fromtimestamp(model_stats.st_mtime).isoformat(),
                        'model_size_mb': round(model_stats.st_size / (1024 * 1024), 2),
                        'model_type': type(self.models[model_name]).__name__
                    }
            except Exception as e:
                logger.error(f"Error getting performance for {model_name}: {str(e)}")
        
        return performance
    
    def auto_optimize_hyperparameters(self, model_type: str = 'neural_ranking') -> bool:
        """Automatically optimize hyperparameters using GridSearch"""
        try:
            # Get training data
            with get_db_connection(self.db_path) as conn:
                df = pd.read_sql_query('''
                    SELECT search_volume, difficulty, cpc, organic_traffic, 
                           conversion_rate, ranking_position
                    FROM keyword_performance 
                    WHERE ranking_position IS NOT NULL
                ''', conn)
            
            if len(df) < 100:
                logger.warning("Insufficient data for hyperparameter optimization")
                return False
            
            # Prepare data
            features = ['search_volume', 'difficulty', 'cpc', 'organic_traffic', 'conversion_rate']
            X = df[features].fillna(0)
            y = df['ranking_position']
            
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Define parameter grid
            param_grid = {
                'hidden_layer_sizes': [(50,), (100,), (50, 25), (100, 50), (100, 50, 25)],
                'activation': ['relu', 'tanh'],
                'alpha': [0.0001, 0.001, 0.01],
                'learning_rate': ['constant', 'adaptive']
            }
            
            # Create model
            model = MLPRegressor(max_iter=500, random_state=42)
            
            # Grid search
            grid_search = GridSearchCV(
                model, param_grid, cv=5, scoring='neg_mean_squared_error', n_jobs=-1
            )
            
            grid_search.fit(X_scaled, y)
            
            # Save optimized model
            best_model = grid_search.best_estimator_
            model_path = os.path.join(self.models_dir, f'optimized_{model_type}_model.pkl')
            scaler_path = os.path.join(self.models_dir, f'optimized_{model_type}_scaler.pkl')
            
            joblib.dump(best_model, model_path)
            joblib.dump(scaler, scaler_path)
            
            self.models[f'optimized_{model_type}'] = best_model
            self.scalers[f'optimized_{model_type}'] = scaler
            
            logger.info(f"Hyperparameter optimization completed. Best params: {grid_search.best_params_}")
            return True
            
        except Exception as e:
            logger.error(f"Error in hyperparameter optimization: {str(e)}")
            return False