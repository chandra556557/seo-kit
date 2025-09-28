#!/usr/bin/env python3
"""
Test script for all backend API endpoints
"""
import requests
import json

def test_api_endpoints():
    base_url = 'http://localhost:5000/api'
    endpoints = [
        ('Social Media', '/social-media/accounts'),
        ('Marketing Automation', '/marketing-automation/workflows'),
        ('Paid Advertising', '/paid-advertising/accounts'),
        ('Content Marketing', '/content-marketing/content'),
        ('Email Marketing', '/email-marketing/campaigns'),
        ('Lead Generation', '/lead-generation/forms'),
        ('Analytics Reporting', '/analytics-reporting/widgets'),
        ('Integration Management', '/integration-management/integrations')
    ]

    print('Testing Backend API Endpoints:')
    print('=' * 50)

    success_count = 0
    total_count = len(endpoints)

    for name, endpoint in endpoints:
        try:
            response = requests.get(f'{base_url}{endpoint}', timeout=5)
            if response.status_code == 200:
                status = '✅ SUCCESS'
                success_count += 1
                data = response.json()
                if isinstance(data, list):
                    print(f'{name:<25} {status} - Returned {len(data)} items')
                elif isinstance(data, dict) and 'data' in data:
                    print(f'{name:<25} {status} - Returned {len(data["data"])} items')
                else:
                    print(f'{name:<25} {status}')
            else:
                status = f'❌ ERROR ({response.status_code})'
                print(f'{name:<25} {status}')
        except Exception as e:
            print(f'{name:<25} ❌ CONNECTION ERROR: {str(e)[:50]}')

    print()
    print('=' * 50)
    print(f'API Testing Complete! {success_count}/{total_count} endpoints working')
    
    if success_count == total_count:
        print('🎉 All API endpoints are working correctly!')
    else:
        print(f'⚠️  {total_count - success_count} endpoints need attention')

if __name__ == '__main__':
    test_api_endpoints()