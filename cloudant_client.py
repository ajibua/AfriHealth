"""
IBM Cloudant database client for AfriHealth
Handles storage and retrieval of assessment data
"""

import os
from datetime import datetime, timedelta
from typing import Dict, List, Any
from dotenv import load_dotenv
from ibmcloudant.cloudant_v1 import CloudantV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

load_dotenv()


class CloudantClient:
    """Client for interacting with IBM Cloudant database"""
    
    def __init__(self):
        """Initialize Cloudant client with credentials from environment"""
        self.url = os.getenv("CLOUDANT_URL")
        self.api_key = os.getenv("CLOUDANT_API_KEY")
        
        if not self.url or not self.api_key:
            raise ValueError("CLOUDANT_URL and CLOUDANT_API_KEY must be set in .env file")
        
        # Initialize authenticator and client
        authenticator = IAMAuthenticator(self.api_key)
        self.client = CloudantV1(authenticator=authenticator)
        self.client.set_service_url(self.url)
        
        # Database name
        self.db_name = "afrihealth-triage-db"
        
        # Ensure database exists
        self._ensure_database()
    
    def _ensure_database(self):
        """Create database if it doesn't exist"""
        try:
            self.client.get_database_information(db=self.db_name).get_result()
            print(f"✅ Connected to existing database: {self.db_name}")
        except Exception as e:
            # Database doesn't exist, create it
            print(f"Database '{self.db_name}' not found. Creating new database...")
            try:
                result = self.client.put_database(db=self.db_name).get_result()
                print(f"✅ Successfully created database: {self.db_name}")
                print(f"   Result: {result}")
            except Exception as create_error:
                print(f"❌ Error creating database: {str(create_error)}")
                raise
    
    def save_assessment(self, assessment_data: Dict[str, Any]) -> str:
        """
        Save an assessment to the database
        
        Args:
            assessment_data: Dictionary containing assessment information
        
        Returns:
            Document ID of the saved assessment
        """
        try:
            # Add timestamp if not present
            if 'timestamp' not in assessment_data:
                assessment_data['timestamp'] = datetime.utcnow().isoformat()
            
            # Add document type
            assessment_data['type'] = 'assessment'
            
            # Save to database
            response = self.client.post_document(
                db=self.db_name,
                document=assessment_data
            ).get_result()
            
            return response['id']
        except Exception as e:
            print(f"Error saving assessment: {str(e)}")
            raise
    
    def get_all_assessments(self) -> List[Dict[str, Any]]:
        """
        Retrieve all assessments from the database
        
        Returns:
            List of assessment documents
        """
        try:
            response = self.client.post_all_docs(
                db=self.db_name,
                include_docs=True
            ).get_result()
            
            assessments = []
            for row in response['rows']:
                if 'doc' in row and row['doc'].get('type') == 'assessment':
                    assessments.append(row['doc'])
            
            return assessments
        except Exception as e:
            print(f"Error retrieving assessments: {str(e)}")
            return []
    
    def get_analytics_data(self) -> Dict[str, Any]:
        """
        Calculate analytics from stored assessments
        
        Returns:
            Dictionary containing analytics metrics
        """
        try:
            assessments = self.get_all_assessments()
            
            if not assessments:
                # Return default data if no assessments
                return self._get_default_analytics()
            
            # Calculate metrics
            total_assessments = len(assessments)
            
            # Urgency distribution
            urgency_counts = {'low': 0, 'medium': 0, 'high': 0}
            for assessment in assessments:
                urgency = assessment.get('urgency_level', 'unknown').lower()
                if urgency in urgency_counts:
                    urgency_counts[urgency] += 1
            
            # Calculate percentages
            urgency_distribution = {
                'low': round((urgency_counts['low'] / total_assessments) * 100) if total_assessments > 0 else 0,
                'medium': round((urgency_counts['medium'] / total_assessments) * 100) if total_assessments > 0 else 0,
                'high': round((urgency_counts['high'] / total_assessments) * 100) if total_assessments > 0 else 0
            }
            
            # Daily trends (last 7 days)
            daily_trends = self._calculate_daily_trends(assessments)
            
            # Calculate growth (compare to previous period)
            assessment_change = self._calculate_growth(assessments)
            
            # Count unique users (based on patient names)
            unique_users = len(set(a.get('patient_name', '') for a in assessments if a.get('patient_name')))
            
            return {
                "total_assessments": total_assessments,
                "assessment_change": assessment_change,
                "avg_response_time": 2.3,  # This would need actual timing data
                "accuracy_rate": 95,  # This would need validation data
                "active_users": unique_users,
                "user_growth": 18,  # This would need historical comparison
                "urgency_distribution": urgency_distribution,
                "urgency_counts": urgency_counts,
                "daily_trends": daily_trends
            }
        except Exception as e:
            print(f"Error calculating analytics: {str(e)}")
            return self._get_default_analytics()
    
    def _calculate_daily_trends(self, assessments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Calculate daily assessment trends for the last 7 days"""
        # Get last 7 days
        today = datetime.utcnow().date()
        days = []
        day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        for i in range(6, -1, -1):
            date = today - timedelta(days=i)
            day_name = day_names[date.weekday()]
            days.append({'date': date, 'day': day_name, 'count': 0})
        
        # Count assessments per day
        for assessment in assessments:
            timestamp_str = assessment.get('timestamp', '')
            if timestamp_str:
                try:
                    assessment_date = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00')).date()
                    for day in days:
                        if day['date'] == assessment_date:
                            day['count'] += 1
                            break
                except Exception:
                    pass
        
        # Calculate percentages (relative to max)
        max_count = max((d['count'] for d in days), default=1)
        for day in days:
            day['percentage'] = round((day['count'] / max_count) * 100) if max_count > 0 else 0
        
        return [{'day': d['day'], 'count': d['count'], 'percentage': d['percentage']} for d in days]
    
    def _calculate_growth(self, assessments: List[Dict[str, Any]]) -> int:
        """Calculate growth percentage compared to previous period"""
        if not assessments:
            return 0
        
        # Get assessments from last 7 days and previous 7 days
        today = datetime.utcnow().date()
        last_week_start = today - timedelta(days=7)
        prev_week_start = today - timedelta(days=14)
        
        last_week_count = 0
        prev_week_count = 0
        
        for assessment in assessments:
            timestamp_str = assessment.get('timestamp', '')
            if timestamp_str:
                try:
                    assessment_date = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00')).date()
                    if assessment_date >= last_week_start:
                        last_week_count += 1
                    elif assessment_date >= prev_week_start:
                        prev_week_count += 1
                except Exception:
                    pass
        
        if prev_week_count == 0:
            return 100 if last_week_count > 0 else 0
        
        growth = round(((last_week_count - prev_week_count) / prev_week_count) * 100)
        return growth
    
    def _get_default_analytics(self) -> Dict[str, Any]:
        """Return default analytics when no data is available"""
        return {
            "total_assessments": 0,
            "assessment_change": 0,
            "avg_response_time": 0,
            "accuracy_rate": 0,
            "active_users": 0,
            "user_growth": 0,
            "urgency_distribution": {"low": 0, "medium": 0, "high": 0},
            "urgency_counts": {"low": 0, "medium": 0, "high": 0},
            "daily_trends": [
                {"day": "Mon", "count": 0, "percentage": 0},
                {"day": "Tue", "count": 0, "percentage": 0},
                {"day": "Wed", "count": 0, "percentage": 0},
                {"day": "Thu", "count": 0, "percentage": 0},
                {"day": "Fri", "count": 0, "percentage": 0},
                {"day": "Sat", "count": 0, "percentage": 0},
                {"day": "Sun", "count": 0, "percentage": 0}
            ]
        }

# Made with Bob
