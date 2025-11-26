"""
Job Parser Example - Chapter 5
"""

from system import JobParsingSystem
from test_cases import get_test_cases


# Create the parsing system
parser_system = JobParsingSystem()

# Test with sample job postings
test_cases = get_test_cases()
job_texts = [case["input"] for case in test_cases]

# Process all test cases
results = parser_system.batch_process(job_texts)

print(f"Processed {results['total_processed']} job postings")
print(f"Success rate: {results['success_rate']:.1f}%")

# Examine individual results
for i, result in enumerate(results['results']):
    if result['success']:
        job_data = result['data']
        print(f"Job {i+1}: {job_data.job_title} at {job_data.company_name}")
        print(f"  Skills: {', '.join(job_data.required_skills)}")
        if job_data.salary_min and job_data.salary_max:
            print(f"  Salary: ${job_data.salary_min:,} - ${job_data.salary_max:,}")
    else:
        print(f"Job {i+1}: Failed - {result['error']}")
