import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, List, Optional, Any
import sqlite3
from jinja2 import Template
import requests
from dotenv import load_dotenv
from utils.database import get_db_connection

load_dotenv()

class ReportService:
    def __init__(self, db_path: str = 'seo_data.db'):
        self.db_path = db_path
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_username = os.getenv('SMTP_USERNAME')
        self.smtp_password = os.getenv('SMTP_PASSWORD')
        self.slack_webhook_url = os.getenv('SLACK_WEBHOOK_URL')
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def generate_seo_report(self, period: str = 'weekly') -> Dict[str, Any]:
        """
        Generate SEO report for the specified period.
        
        Args:
            period: Either 'weekly' or 'monthly'
            
        Returns:
            Dictionary containing the report data
        """
        end_date = datetime.now()
        if period == 'weekly':
            start_date = end_date - timedelta(weeks=1)
        else:  # monthly
            start_date = end_date - timedelta(days=30)

        report = {
            'period': period,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d'),
            'metrics': {},
            'top_pages': [],
            'issues': []
        }

        try:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get organic traffic data
                cursor.execute("""
                    SELECT date, organic_traffic, avg_position, backlinks, referring_domains
                    FROM seo_metrics 
                    WHERE date BETWEEN ? AND ?
                    ORDER BY date
                """, (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
                
                metrics_data = cursor.fetchall()
                
                if metrics_data:
                    # Calculate metrics
                    first_day = metrics_data[0]
                    last_day = metrics_data[-1]
                    
                    report['metrics'] = {
                        'organic_traffic': {
                            'current': last_day[1],
                            'change': self._calculate_change(first_day[1], last_day[1])
                        },
                        'avg_position': {
                            'current': last_day[2],
                            'change': self._calculate_change(first_day[2], last_day[2], reverse=True)
                        },
                        'backlinks': {
                            'current': last_day[3],
                            'change': self._calculate_change(first_day[3], last_day[3])
                        },
                        'referring_domains': {
                            'current': last_day[4],
                            'change': self._calculate_change(first_day[4], last_day[4])
                        }
                    }
                    
                    # Get top performing pages
                    cursor.execute("""
                        SELECT url, organic_traffic, avg_position
                        FROM page_metrics
                        WHERE date = ?
                        ORDER BY organic_traffic DESC
                        LIMIT 5
                    """, (end_date.strftime('%Y-%m-%d'),))
                    
                    report['top_pages'] = [
                        {'url': row[0], 'traffic': row[1], 'position': row[2]}
                        for row in cursor.fetchall()
                    ]
                    
                    # Identify critical issues
                    report['issues'] = self._identify_issues(metrics_data)
                    
        except sqlite3.Error as e:
            self.logger.error(f"Database error: {e}")
            raise
            
        return report
        
    def _calculate_change(self, old: float, new: float, reverse: bool = False) -> float:
        """Calculate percentage change between two values."""
        if not old:
            return 0
        change = ((new - old) / old) * 100
        return -change if reverse else change
        
    def _identify_issues(self, metrics_data: list) -> List[Dict]:
        """Identify potential SEO issues from metrics data."""
        issues = []
        
        # Check for traffic drops
        if len(metrics_data) > 1:
            max_traffic = max(m[1] for m in metrics_data)
            min_traffic = min(m[1] for m in metrics_data)
            
            if (max_traffic - min_traffic) / max_traffic > 0.3:  # More than 30% drop
                issues.append({
                    'type': 'traffic_drop',
                    'severity': 'high',
                    'message': 'Significant traffic drop detected',
                    'details': f'Traffic dropped by {int((1 - (min_traffic / max_traffic)) * 100)}%'
                })
                
        # Add more issue detection logic here
        
        return issues
        
    def send_email_report(self, to_email: str, report: Dict) -> bool:
        """Send the SEO report via email."""
        if not all([self.smtp_username, self.smtp_password, to_email]):
            self.logger.error("Missing email configuration")
            return False
            
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_username
            msg['To'] = to_email
            msg['Subject'] = f"SEO {report['period'].title()} Report - {datetime.now().strftime('%Y-%m-%d')}"
            
            # Create HTML content
            html = f"""
            <html>
            <body>
                <h2>SEO {report['period']} Report ({report['start_date']} to {report['end_date']})</h2>
                <h3>Key Metrics</h3>
                <ul>
                    <li>Organic Traffic: {report['metrics']['organic_traffic']['current']} ({report['metrics']['organic_traffic']['change']:.1f}%)</li>
                    <li>Average Position: {report['metrics']['avg_position']['current']:.1f} ({report['metrics']['avg_position']['change']:.1f}%)</li>
                    <li>Backlinks: {report['metrics']['backlinks']['current']} ({report['metrics']['backlinks']['change']:.1f}%)</li>
                </ul>
                
                <h3>Top Performing Pages</h3>
                <ol>
                    {"".join(f"<li>{page['url']} - {page['traffic']} visits (Pos: {page['position']:.1f})</li>" for page in report['top_pages'])}
                </ol>
                
                {self._format_issues_html(report['issues']) if report['issues'] else ""}
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
                
            self.logger.info(f"Email report sent to {to_email}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")
            return False
            
    def send_slack_alert(self, message: str, report: Dict = None) -> bool:
        """Send a critical alert to Slack."""
        if not self.slack_webhook_url:
            self.logger.warning("Slack webhook URL not configured")
            return False
            
        try:
            blocks = [
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*SEO Alert*\n{message}"
                    }
                }
            ]
            
            if report:
                blocks.append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Period*: {report['start_date']} to {report['end_date']}\n"
                               f"*Traffic*: {report['metrics']['organic_traffic']['current']} ({report['metrics']['organic_traffic']['change']:.1f}%)"
                    }
                })
                
                if report.get('issues'):
                    blocks.append({
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Issues Found*: {len(report['issues'])}"
                        }
                    })
            
            payload = {
                "text": message,
                "blocks": blocks
            }
            
            response = requests.post(
                self.slack_webhook_url,
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code != 200:
                self.logger.error(f"Slack API error: {response.text}")
                return False
                
            self.logger.info("Slack alert sent successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send Slack alert: {e}")
            return False
            
    def _format_issues_html(self, issues):
        """Helper method to format issues as HTML."""
        if not issues:
            return ""
        
        issues_html = ''.join(
            f'<li>{issue["message"]} - {issue["details"]}</li>' 
            for issue in issues
        )
        return f'<h3>Critical Issues ({len(issues)})</h3><ul>{issues_html}</ul>'
            
    def schedule_reports(self) -> None:
        """Schedule weekly and monthly reports."""
        # This would be set up with a scheduler like APScheduler or Celery
        # For now, it's just a placeholder
        self.logger.info("Report scheduling would be implemented here")
