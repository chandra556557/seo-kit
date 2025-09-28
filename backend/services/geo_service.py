import requests
import sqlite3
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import time

class GeoService:
    def __init__(self, db_path: str = 'seo_data.db'):
        self.db_path = db_path
        self.geolocator = Nominatim(user_agent="seo_platform_geo_service")
        self.logger = logging.getLogger(__name__)
        self.init_database()
    
    def init_database(self):
        """Initialize geo-location related database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Locations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                latitude REAL,
                longitude REAL,
                city TEXT,
                state TEXT,
                country TEXT,
                postal_code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Local rankings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_rankings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                keyword TEXT NOT NULL,
                position INTEGER,
                search_volume INTEGER,
                competition_level TEXT,
                local_pack_position INTEGER,
                gmb_ranking INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # Local competitors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_competitors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                competitor_name TEXT NOT NULL,
                competitor_address TEXT,
                competitor_lat REAL,
                competitor_lng REAL,
                distance_km REAL,
                gmb_rating REAL,
                gmb_reviews INTEGER,
                website_url TEXT,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        # Local search performance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS local_search_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_id INTEGER,
                date DATE,
                impressions INTEGER DEFAULT 0,
                clicks INTEGER DEFAULT 0,
                ctr REAL DEFAULT 0.0,
                avg_position REAL DEFAULT 0.0,
                local_pack_impressions INTEGER DEFAULT 0,
                local_pack_clicks INTEGER DEFAULT 0,
                gmb_views INTEGER DEFAULT 0,
                gmb_actions INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (location_id) REFERENCES locations (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_location(self, name: str, address: str) -> Dict:
        """Add a new location with geocoding"""
        try:
            # Geocode the address
            location = self.geolocator.geocode(address)
            if not location:
                return {"success": False, "error": "Could not geocode address"}
            
            # Parse address components
            address_parts = location.raw.get('display_name', '').split(', ')
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO locations (name, address, latitude, longitude, city, state, country)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                name,
                address,
                location.latitude,
                location.longitude,
                address_parts[-4] if len(address_parts) > 3 else '',
                address_parts[-3] if len(address_parts) > 2 else '',
                address_parts[-1] if address_parts else ''
            ))
            
            location_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "location_id": location_id,
                "coordinates": {
                    "latitude": location.latitude,
                    "longitude": location.longitude
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error adding location: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_locations(self) -> List[Dict]:
        """Get all locations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, address, latitude, longitude, city, state, country, created_at
            FROM locations
            ORDER BY created_at DESC
        ''')
        
        locations = []
        for row in cursor.fetchall():
            locations.append({
                "id": row[0],
                "name": row[1],
                "address": row[2],
                "latitude": row[3],
                "longitude": row[4],
                "city": row[5],
                "state": row[6],
                "country": row[7],
                "created_at": row[8]
            })
        
        conn.close()
        return locations
    
    def track_local_ranking(self, location_id: int, keyword: str, position: int, 
                           search_volume: int = 0, local_pack_position: int = None) -> Dict:
        """Track local search ranking for a keyword"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO local_rankings 
                (location_id, keyword, position, search_volume, local_pack_position)
                VALUES (?, ?, ?, ?, ?)
            ''', (location_id, keyword, position, search_volume, local_pack_position))
            
            conn.commit()
            conn.close()
            
            return {"success": True, "message": "Local ranking tracked successfully"}
            
        except Exception as e:
            self.logger.error(f"Error tracking local ranking: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_local_rankings(self, location_id: int, days: int = 30) -> List[Dict]:
        """Get local rankings for a location"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT keyword, position, search_volume, local_pack_position, created_at
            FROM local_rankings
            WHERE location_id = ? AND created_at >= datetime('now', '-{} days')
            ORDER BY created_at DESC
        '''.format(days), (location_id,))
        
        rankings = []
        for row in cursor.fetchall():
            rankings.append({
                "keyword": row[0],
                "position": row[1],
                "search_volume": row[2],
                "local_pack_position": row[3],
                "created_at": row[4]
            })
        
        conn.close()
        return rankings
    
    def find_local_competitors(self, location_id: int, radius_km: float = 10.0) -> List[Dict]:
        """Find local competitors within a radius"""
        try:
            # Get the location coordinates
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT latitude, longitude FROM locations WHERE id = ?', (location_id,))
            location_data = cursor.fetchone()
            
            if not location_data:
                return []
            
            lat, lng = location_data
            
            # This would typically integrate with Google Places API or similar
            # For now, we'll return mock data structure
            competitors = [
                {
                    "name": "Local Competitor 1",
                    "address": "123 Main St",
                    "distance_km": 2.5,
                    "rating": 4.2,
                    "reviews": 150,
                    "website": "https://competitor1.com",
                    "phone": "(555) 123-4567"
                },
                {
                    "name": "Local Competitor 2", 
                    "address": "456 Oak Ave",
                    "distance_km": 5.1,
                    "rating": 3.8,
                    "reviews": 89,
                    "website": "https://competitor2.com",
                    "phone": "(555) 987-6543"
                }
            ]
            
            conn.close()
            return competitors
            
        except Exception as e:
            self.logger.error(f"Error finding local competitors: {str(e)}")
            return []
    
    def get_local_search_suggestions(self, location_id: int, business_type: str) -> List[Dict]:
        """Get local search keyword suggestions"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT city, state FROM locations WHERE id = ?', (location_id,))
            location_data = cursor.fetchone()
            
            if not location_data:
                return []
            
            city, state = location_data
            
            # Generate local keyword suggestions
            base_keywords = [
                f"{business_type} in {city}",
                f"{business_type} near me",
                f"best {business_type} {city}",
                f"{business_type} {city} {state}",
                f"local {business_type}",
                f"{city} {business_type} services",
                f"top {business_type} {city}",
                f"{business_type} reviews {city}"
            ]
            
            suggestions = []
            for i, keyword in enumerate(base_keywords):
                suggestions.append({
                    "keyword": keyword,
                    "search_volume": max(100, 1000 - (i * 100)),  # Mock data
                    "competition": "medium",
                    "local_difficulty": min(85, 30 + (i * 5))
                })
            
            conn.close()
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting local search suggestions: {str(e)}")
            return []
    
    def analyze_local_seo_performance(self, location_id: int) -> Dict:
        """Analyze local SEO performance metrics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get recent performance data
            cursor.execute('''
                SELECT AVG(impressions), AVG(clicks), AVG(ctr), AVG(avg_position),
                       AVG(local_pack_impressions), AVG(gmb_views)
                FROM local_search_performance
                WHERE location_id = ? AND date >= date('now', '-30 days')
            ''', (location_id,))
            
            performance_data = cursor.fetchone()
            
            # Get ranking trends
            cursor.execute('''
                SELECT AVG(position), COUNT(DISTINCT keyword)
                FROM local_rankings
                WHERE location_id = ? AND created_at >= datetime('now', '-30 days')
            ''', (location_id,))
            
            ranking_data = cursor.fetchone()
            
            conn.close()
            
            return {
                "performance_metrics": {
                    "avg_impressions": round(performance_data[0] or 0, 2),
                    "avg_clicks": round(performance_data[1] or 0, 2),
                    "avg_ctr": round(performance_data[2] or 0, 4),
                    "avg_position": round(performance_data[3] or 0, 2),
                    "local_pack_impressions": round(performance_data[4] or 0, 2),
                    "gmb_views": round(performance_data[5] or 0, 2)
                },
                "ranking_metrics": {
                    "avg_ranking_position": round(ranking_data[0] or 0, 2),
                    "tracked_keywords": ranking_data[1] or 0
                },
                "recommendations": self._generate_local_seo_recommendations(location_id)
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing local SEO performance: {str(e)}")
            return {"error": str(e)}
    
    def _generate_local_seo_recommendations(self, location_id: int) -> List[str]:
        """Generate local SEO recommendations"""
        recommendations = [
            "Optimize Google My Business profile with complete information",
            "Encourage customer reviews and respond to all reviews",
            "Create location-specific landing pages",
            "Build local citations and directory listings",
            "Use local schema markup on your website",
            "Create locally-focused content and blog posts",
            "Optimize for 'near me' search queries",
            "Build relationships with local businesses for backlinks"
        ]
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def get_geo_analytics_dashboard(self, location_id: int) -> Dict:
        """Get comprehensive geo analytics for dashboard"""
        try:
            location_data = self.get_locations()
            location = next((loc for loc in location_data if loc['id'] == location_id), None)
            
            if not location:
                return {"error": "Location not found"}
            
            rankings = self.get_local_rankings(location_id, 30)
            competitors = self.find_local_competitors(location_id)
            performance = self.analyze_local_seo_performance(location_id)
            
            return {
                "location": location,
                "recent_rankings": rankings[:10],
                "competitors": competitors,
                "performance_analysis": performance,
                "total_tracked_keywords": len(rankings),
                "competitor_count": len(competitors)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting geo analytics dashboard: {str(e)}")
            return {"error": str(e)}