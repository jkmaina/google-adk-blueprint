"""
Comprehensive test cases for the job parser
"""

from typing import List, Dict, Any


def get_test_cases() -> List[Dict[str, Any]]:
    """Comprehensive test cases for the job parser"""
    
    test_cases = [
        {
            "name": "Standard Tech Job",
            "input": """Senior Python Developer - TechCorp
            
We're seeking a Senior Python Developer with 5+ years of experience to join our growing team. 

Required skills:
- Python, Django, PostgreSQL
- AWS, Docker, Git

Preferred:
- React, TypeScript
- Kubernetes experience

Salary: $90,000 - $120,000
Location: Remote (US only)

Apply: careers@techcorp.com""",
            
            "expected": {
                "job_title": "Senior Python Developer",
                "company_name": "TechCorp",
                "experience_years_min": 5,
                "required_skills": ["Python", "Django", "PostgreSQL", "AWS", "Docker", "Git"],
                "salary_min": 90000,
                "salary_max": 120000,
                "location_type": "remote"
            }
        },
        
        {
            "name": "Marketing Role",
            "input": """Marketing Manager Position at StartupXYZ
            
Looking for an experienced Marketing Manager (3+ years) to lead our digital marketing efforts.

Must have experience with:
- Google Ads, Facebook Ads
- SEO/SEM, Analytics
- Content marketing

Salary range: $60K-$80K
Location: San Francisco, CA (Hybrid work available)

Send resume to: hiring@startupxyz.com""",
            
            "expected": {
                "job_title": "Marketing Manager", 
                "company_name": "StartupXYZ",
                "experience_years_min": 3,
                "location_type": "hybrid",
                "location_city": "San Francisco"
            }
        },
        
        {
            "name": "Entry Level Position",
            "input": """Junior Data Analyst - DataCorp
            
Great opportunity for recent graduates! No experience required.

We'll train you in:
- SQL, Python, Excel
- Tableau, Power BI

Starting salary: $45,000
Office location: Austin, TX

Contact: jobs@datacorp.com""",
            
            "expected": {
                "job_title": "Junior Data Analyst",
                "company_name": "DataCorp", 
                "experience_years_min": 0,
                "salary_min": 45000,
                "location_type": "onsite",
                "location_city": "Austin"
            }
        },
        
        {
            "name": "Complex Job Posting",
            "input": """We're looking for a Senior Python Developer to join our awesome team at TechCorp! 
Must have 5+ years experience with Python, Django, and AWS. Remote work available. 
Salary range $90k-$120k. Send resume to jobs@techcorp.com""",
            
            "expected": {
                "job_title": "Senior Python Developer",
                "company_name": "TechCorp", 
                "experience_years_min": 5,
                "required_skills": ["Python", "Django", "AWS"],
                "salary_min": 90000,
                "salary_max": 120000,
                "location_type": "remote",
                "contact_email": "jobs@techcorp.com"
            }
        },
        
        {
            "name": "Frontend Developer Role",
            "input": """Frontend Developer - WebStudio Inc.
            
Join our creative team! Looking for a Frontend Developer with 2+ years experience.

Required:
- JavaScript, React, CSS
- HTML5, responsive design
- Git version control

Nice to have:
- TypeScript, Next.js
- UI/UX design skills

Compensation: $70,000 - $95,000 annually
Work arrangement: Hybrid (3 days in office)
Location: Seattle, WA

Apply at: careers@webstudio.com""",
            
            "expected": {
                "job_title": "Frontend Developer",
                "company_name": "WebStudio Inc",
                "experience_years_min": 2,
                "required_skills": ["JavaScript", "React", "CSS", "HTML5", "Git"],
                "preferred_skills": ["TypeScript", "Next.js"],
                "salary_min": 70000,
                "salary_max": 95000,
                "location_type": "hybrid",
                "location_city": "Seattle",
                "contact_email": "careers@webstudio.com"
            }
        }
    ]
    
    return test_cases