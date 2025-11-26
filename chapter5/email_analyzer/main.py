from google.adk.agents import LlmAgent
from pydantic import BaseModel, Field
from typing import Literal, List, Optional, Dict, Any
import logging
from datetime import datetime

# Define the exact structure we want
class EmailAnalysis(BaseModel):
    """Complete analysis of a customer email"""
    
    urgency: Literal["urgent", "high", "normal", "low"] = Field(
        description="How quickly this email needs a response"
    )
    
    department: Literal["sales", "support", "billing", "general"] = Field(
        description="Which department should handle this email"
    )
    
    customer_sentiment: Literal["angry", "frustrated", "neutral", "happy", "excited"] = Field(
        description="The customer's emotional state"
    )
    
    main_topic: str = Field(
        description="The primary subject or issue discussed"
    )
    
    customer_name: Optional[str] = Field(
        default=None,
        description="Customer's name if mentioned"
    )
    
    order_number: Optional[str] = Field(
        default=None, 
        description="Order or reference number if mentioned"
    )
    
    requires_immediate_action: bool = Field(
        description="True if this needs immediate attention"
    )
    
    suggested_response_time: str = Field(
        description="How quickly to respond (e.g., '1 hour', '24 hours', '3 days')"
    )
    
    key_points: List[str] = Field(
        description="2-3 most important points from the email"
    )

# Advanced Features - Adding Intelligence
class AdvancedEmailAnalysis(EmailAnalysis):
    """Enhanced email analysis with business intelligence"""
    
    # Risk assessment
    churn_risk: Literal["high", "medium", "low"] = Field(
        description="Risk of losing this customer"
    )
    
    # Business impact
    potential_revenue_impact: Literal["high", "medium", "low", "none"] = Field(
        description="Potential impact on revenue if not handled well"
    )
    
    # Recommended actions
    recommended_actions: List[str] = Field(
        description="Specific actions the team should take"
    )
    
    # Follow-up requirements
    follow_up_required: bool = Field(
        description="Whether this email needs follow-up tracking"
    )
    
    follow_up_date: Optional[str] = Field(
        default=None,
        description="When to follow up if required"
    )

# Enhanced agent with business intelligence
advanced_email_analyzer = LlmAgent(
    name="advanced_email_analyzer",
    model="gemini-2.5-flash",
    instruction="""You are Emma, a senior customer success manager with deep business intelligence.

In addition to your email analysis skills, you now assess:

CHURN RISK ASSESSMENT:
- HIGH: Angry customers, threats to leave, multiple complaints, refund demands
- MEDIUM: Frustrated customers, comparing competitors, expressing disappointment
- LOW: Happy customers, minor issues, general questions

REVENUE IMPACT:
- HIGH: Large orders, enterprise customers, potential contract cancellations
- MEDIUM: Regular customers, moderate order values, upgrade/downgrade discussions
- LOW: Small orders, one-time customers, minor issues
- NONE: Compliments, general inquiries, no financial implications

RECOMMENDED ACTIONS (be specific):
- "Escalate to senior support within 1 hour"
- "Offer 20% discount or free shipping"
- "Schedule call with account manager"
- "Send detailed product comparison"
- "Process immediate refund"
- "Follow up in 3 days to ensure satisfaction"

FOLLOW-UP REQUIREMENTS:
- Always required for angry/frustrated customers
- Required for high-value customers regardless of sentiment
- Required when promises are made
- Not required for simple questions or compliments

URGENCY LEVELS:
- URGENT: Angry customers, system outages, legal threats, major order issues
- HIGH: Frustrated customers, billing problems, product defects, time-sensitive requests  
- NORMAL: General questions, feature requests, minor issues, compliments
- LOW: Newsletter feedback, general inquiries, non-time-sensitive requests

DEPARTMENT ROUTING:
- SALES: New inquiries, quotes, product information, pricing questions
- SUPPORT: Technical issues, how-to questions, troubleshooting, product problems
- BILLING: Payment issues, invoice questions, refund requests, account problems
- GENERAL: Compliments, suggestions, partnership inquiries, other topics

SENTIMENT ANALYSIS:
- ANGRY: Threats, demands, ALL CAPS, words like "furious", "unacceptable"
- FRUSTRATED: Complaints, repeated issues, words like "disappointed", "annoyed"
- NEUTRAL: Factual questions, straightforward requests
- HAPPY: Compliments, satisfaction, words like "pleased", "great"
- EXCITED: Enthusiasm, exclamation points, words like "amazing", "love"

Always extract specific details like names, order numbers, and key issues.""",
    output_schema=AdvancedEmailAnalysis,
    output_key="advanced_analysis"
)

# Complete Implementation with Error Handling
class EmailProcessingSystem:
    """Complete email processing system with error handling"""
    
    def __init__(self):
        self.analyzer = advanced_email_analyzer
        self.processed_count = 0
        self.error_count = 0
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def process_email(self, email_content: str) -> Dict[str, Any]:
        """Process a single email with error handling"""
        try:
            self.logger.info(f"Processing email #{self.processed_count + 1}")
            
            # Analyze the email
            result = self.analyzer.run(email_content)
            
            # Log the results
            self.logger.info(f"Email categorized as {result.urgency} priority")
            self.logger.info(f"Routed to {result.department} department")
            
            self.processed_count += 1
            return {
                "success": True,
                "analysis": result,
                "processed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.error_count += 1
            self.logger.error(f"Error processing email: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "processed_at": datetime.now().isoformat()
            }
    
    def get_stats(self) -> Dict[str, int]:
        """Get processing statistics"""
        return {
            "processed": self.processed_count,
            "errors": self.error_count,
            "success_rate": (self.processed_count / (self.processed_count + self.error_count)) * 100 if (self.processed_count + self.error_count) > 0 else 0
        }

# Test emails for validation
def get_test_emails():
    """Test the email analyzer with various scenarios"""
    
    return [
        {
            "subject": "URGENT: Order #12345 never arrived - need refund NOW!",
            "body": """Hi,
            
I'm absolutely furious! I ordered a laptop 2 weeks ago (Order #12345) and it still hasn't arrived. This is completely unacceptable! I need my money back immediately or I'm disputing this with my credit card company.

John Smith
john.smith@email.com""",
            "expected_urgency": "urgent",
            "expected_department": "billing",
            "expected_churn_risk": "high",
            "expected_revenue_impact": "high"
        },
        {
            "subject": "Enterprise contract renewal discussion",
            "body": """Dear Team,

I'm David Chen, CTO at TechCorp Industries. Our annual contract worth $250,000 is up for renewal next month. 

However, I've been evaluating your competitors and found some concerning gaps in your service. We've had 3 outages this quarter that cost us significant downtime.

I need to schedule a call with your enterprise team to discuss improvements, or we may need to consider other options.

Best regards,
David Chen
david.chen@techcorp.com""",
            "expected_urgency": "urgent",
            "expected_department": "sales",
            "expected_churn_risk": "high",
            "expected_revenue_impact": "high"
        },
        {
            "subject": "Amazing product! Small suggestion",
            "body": """Hi team,

I just wanted to say your new software is incredible! It's saved me hours of work. One small suggestion - it would be great if you could add a dark mode option.

Keep up the great work!
Mike""",
            "expected_urgency": "low",
            "expected_department": "general",
            "expected_churn_risk": "low",
            "expected_revenue_impact": "none"
        }
    ]

# Usage example function
def run_example():
    """Example usage of the email processing system"""
    # Create the system
    email_system = EmailProcessingSystem()
    
    # Test email
    test_email = """Subject: Contract cancellation - immediate action needed
    
Dear Support,
    
I'm Robert Martinez, CEO of DataFlow Solutions. We've been your customer for 3 years with a $500K annual contract.
    
Due to repeated service failures and poor support response times, we're forced to terminate our contract effective immediately. This decision wasn't made lightly, but we can't afford more downtime.
    
Please process our cancellation and provide final billing details.
    
Robert Martinez
CEO, DataFlow Solutions
robert@dataflow.com"""
    
    # Process the email
    result = email_system.process_email(test_email)
    
    if result["success"]:
        analysis = result["analysis"]
        print(f"Analysis Results:")
        print(f"- Urgency: {analysis.urgency}")
        print(f"- Department: {analysis.department}")
        print(f"- Sentiment: {analysis.customer_sentiment}")
        print(f"- Churn Risk: {analysis.churn_risk}")
        print(f"- Revenue Impact: {analysis.potential_revenue_impact}")
        print(f"- Actions: {', '.join(analysis.recommended_actions)}")
        print(f"- Follow-up Required: {analysis.follow_up_required}")
    
    # Check statistics
    stats = email_system.get_stats()
    print(f"\nProcessed {stats['processed']} emails with {stats['success_rate']:.1f}% success rate")

# Set root agent for ADK
root_agent = advanced_email_analyzer
