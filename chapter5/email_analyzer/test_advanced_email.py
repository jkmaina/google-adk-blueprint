#!/usr/bin/env python3
"""
Advanced Email Analysis Test Example
Demonstrates the enhanced features with business intelligence
"""

from main import EmailProcessingSystem

def test_advanced_email():
    """Test email that showcases all advanced features"""
    
    # Create the processing system
    email_system = EmailProcessingSystem()
    
    # High-risk enterprise customer email
    enterprise_email = """Subject: URGENT: Contract termination notice - $2M annual deal at risk

Dear Executive Team,

This is Patricia Williams, Chief Procurement Officer at GlobalTech Enterprises. I'm writing to formally notify you of our intent to terminate our enterprise contract (Contract #ENT-2024-789) worth $2,000,000 annually.

Over the past 6 months, we've experienced:
- 12 system outages affecting our 5,000+ employees
- Delayed support responses (average 48+ hours)
- Failed promises from your account team
- Security vulnerabilities that put our data at risk

We've already initiated discussions with your competitors Microsoft and Salesforce. Unless we see immediate executive-level intervention and a comprehensive remediation plan within 48 hours, we will proceed with contract termination.

This affects our entire digital infrastructure serving 50,000+ customers globally. The financial and reputational damage is unacceptable.

I expect a call from your CEO or CTO by end of business tomorrow.

Patricia Williams
Chief Procurement Officer
GlobalTech Enterprises
patricia.williams@globaltech.com
Direct: +1-555-0199
Contract #ENT-2024-789"""

    print("Processing high-risk enterprise email...")
    print("=" * 50)
    
    # Process the email
    result = email_system.process_email(enterprise_email)
    
    if result["success"]:
        analysis = result["analysis"]
        
        print(f"📧 ANALYSIS RESULTS:")
        print(f"   Customer: {analysis.customer_name}")
        print(f"   Topic: {analysis.main_topic}")
        print(f"   Contract: {analysis.order_number}")
        print()
        
        print(f"🚨 PRIORITY & ROUTING:")
        print(f"   Urgency: {analysis.urgency.upper()}")
        print(f"   Department: {analysis.department.upper()}")
        print(f"   Immediate Action: {analysis.requires_immediate_action}")
        print(f"   Response Time: {analysis.suggested_response_time}")
        print()
        
        print(f"💼 BUSINESS INTELLIGENCE:")
        print(f"   Sentiment: {analysis.customer_sentiment.upper()}")
        print(f"   Churn Risk: {analysis.churn_risk.upper()}")
        print(f"   Revenue Impact: {analysis.potential_revenue_impact.upper()}")
        print()
        
        print(f"📋 RECOMMENDED ACTIONS:")
        for i, action in enumerate(analysis.recommended_actions, 1):
            print(f"   {i}. {action}")
        print()
        
        print(f"📅 FOLLOW-UP:")
        print(f"   Required: {analysis.follow_up_required}")
        if analysis.follow_up_date:
            print(f"   Date: {analysis.follow_up_date}")
        print()
        
        print(f"🔍 KEY POINTS:")
        for i, point in enumerate(analysis.key_points, 1):
            print(f"   {i}. {point}")
        
    else:
        print(f"❌ Error processing email: {result['error']}")
    
    # Show system stats
    stats = email_system.get_stats()
    print(f"\n📊 SYSTEM STATS:")
    print(f"   Processed: {stats['processed']} emails")
    print(f"   Success Rate: {stats['success_rate']:.1f}%")

if __name__ == "__main__":
    test_advanced_email()