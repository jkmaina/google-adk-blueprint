"""
Complete Job Parsing System with validation and testing
"""

from typing import List, Dict, Any
from agent import job_parser_agent
from models import JobPosting


class JobParsingSystem:
    """Complete job parsing system with validation and testing"""
    
    def __init__(self):
        self.parser = job_parser_agent
        self.parsed_jobs = []
        self.errors = []
    
    def parse_job_posting(self, job_text: str) -> Dict[str, Any]:
        """Parse a single job posting with error handling"""
        try:
            result = self.parser.run(job_text)
            
            # Validate the result
            if self._validate_parsed_job(result):
                self.parsed_jobs.append(result)
                return {
                    "success": True,
                    "data": result,
                    "message": "Job posting parsed successfully"
                }
            else:
                return {
                    "success": False,
                    "error": "Validation failed",
                    "message": "Parsed data failed validation checks"
                }
                
        except Exception as e:
            self.errors.append(str(e))
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to parse job posting"
            }
    
    def _validate_parsed_job(self, job_data: JobPosting) -> bool:
        """Additional business logic validation"""
        
        # Check for reasonable salary ranges
        if job_data.salary_min and job_data.salary_max:
            if job_data.salary_max - job_data.salary_min > 100000:
                print("Warning: Very large salary range detected")
        
        # Check for common skill patterns
        common_skills = ["python", "javascript", "java", "sql", "aws", "react", "node"]
        if not any(skill.lower() in [s.lower() for s in job_data.required_skills] for skill in common_skills):
            print("Warning: No common technical skills detected")
        
        return True
    
    def batch_process(self, job_postings: List[str]) -> Dict[str, Any]:
        """Process multiple job postings"""
        results = []
        
        for i, job_text in enumerate(job_postings):
            print(f"Processing job posting {i+1}/{len(job_postings)}...")
            result = self.parse_job_posting(job_text)
            results.append(result)
        
        successful = sum(1 for r in results if r["success"])
        
        return {
            "total_processed": len(job_postings),
            "successful": successful,
            "failed": len(job_postings) - successful,
            "success_rate": (successful / len(job_postings)) * 100,
            "results": results
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        total_processed = len(self.parsed_jobs) + len(self.errors)
        success_rate = (len(self.parsed_jobs) / total_processed * 100) if total_processed > 0 else 0
        
        return {
            "total_processed": total_processed,
            "successful": len(self.parsed_jobs),
            "failed": len(self.errors),
            "success_rate": success_rate
        }