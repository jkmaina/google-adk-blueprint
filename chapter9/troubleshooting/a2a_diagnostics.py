#!/usr/bin/env python3
"""
A2A Troubleshooting and Diagnostics - Chapter 9
Comprehensive diagnostic tools for A2A agent systems
"""

import asyncio
import time
import json
import traceback
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import httpx

@dataclass
class DiagnosticResult:
    """Result of a diagnostic check"""
    check_name: str
    status: str  # "pass", "fail", "warning"
    message: str
    details: Dict[str, Any]
    timestamp: str
    duration_ms: float

class A2ADiagnostics:
    """Comprehensive A2A diagnostic toolkit"""
    
    def __init__(self):
        self.results: List[DiagnosticResult] = []
    
    async def run_full_diagnostics(self, agent_url: str) -> Dict[str, Any]:
        """Run complete diagnostic suite for an A2A agent"""
        print(f"Running full diagnostics for: {agent_url}")
        self.results.clear()
        
        # Basic connectivity tests
        await self._check_connectivity(agent_url)
        await self._check_agent_card(agent_url)
        await self._check_health_endpoint(agent_url)
        
        # Performance tests
        await self._check_response_times(agent_url)
        await self._check_concurrent_requests(agent_url)
        
        # Protocol compliance tests
        await self._check_a2a_compliance(agent_url)
        await self._check_error_handling(agent_url)
        
        # Security tests
        await self._check_security_headers(agent_url)
        
        return self._generate_report()
    
    async def _check_connectivity(self, agent_url: str):
        """Test basic network connectivity"""
        start_time = time.time()
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(agent_url)
                
            duration = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                self.results.append(DiagnosticResult(
                    check_name="connectivity",
                    status="pass",
                    message="Agent is reachable",
                    details={"status_code": response.status_code, "response_time_ms": duration},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
            else:
                self.results.append(DiagnosticResult(
                    check_name="connectivity",
                    status="warning",
                    message=f"Unexpected status code: {response.status_code}",
                    details={"status_code": response.status_code},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
                
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="connectivity",
                status="fail",
                message=f"Connection failed: {str(e)}",
                details={"error": str(e), "error_type": type(e).__name__},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_agent_card(self, agent_url: str):
        """Validate agent card structure and content"""
        start_time = time.time()
        
        try:
            card_url = f"{agent_url.rstrip('/')}/.well-known/agent-card.json"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(card_url)
            
            duration = (time.time() - start_time) * 1000
            
            if response.status_code != 200:
                self.results.append(DiagnosticResult(
                    check_name="agent_card",
                    status="fail",
                    message=f"Agent card not found (HTTP {response.status_code})",
                    details={"status_code": response.status_code, "url": card_url},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
                return
            
            # Parse and validate agent card
            try:
                card_data = response.json()
                validation_result = self._validate_agent_card_structure(card_data)
                
                if validation_result["valid"]:
                    self.results.append(DiagnosticResult(
                        check_name="agent_card",
                        status="pass",
                        message="Agent card is valid and well-formed",
                        details={
                            "skills_count": len(card_data.get("skills", [])),
                            "version": card_data.get("version"),
                            "validation": validation_result
                        },
                        timestamp=datetime.utcnow().isoformat(),
                        duration_ms=duration
                    ))
                else:
                    self.results.append(DiagnosticResult(
                        check_name="agent_card",
                        status="fail",
                        message="Agent card validation failed",
                        details={"validation_errors": validation_result["errors"]},
                        timestamp=datetime.utcnow().isoformat(),
                        duration_ms=duration
                    ))
                    
            except json.JSONDecodeError as e:
                self.results.append(DiagnosticResult(
                    check_name="agent_card",
                    status="fail",
                    message="Agent card is not valid JSON",
                    details={"json_error": str(e)},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
                
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="agent_card",
                status="fail",
                message=f"Failed to retrieve agent card: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_health_endpoint(self, agent_url: str):
        """Check if health endpoint is available and responsive"""
        start_time = time.time()
        
        try:
            health_url = f"{agent_url.rstrip('/')}/health"
            
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(health_url)
            
            duration = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                try:
                    health_data = response.json()
                    self.results.append(DiagnosticResult(
                        check_name="health_endpoint",
                        status="pass",
                        message="Health endpoint is responsive",
                        details={"health_data": health_data, "response_time_ms": duration},
                        timestamp=datetime.utcnow().isoformat(),
                        duration_ms=duration
                    ))
                except json.JSONDecodeError:
                    self.results.append(DiagnosticResult(
                        check_name="health_endpoint",
                        status="warning",
                        message="Health endpoint responds but returns invalid JSON",
                        details={"status_code": response.status_code},
                        timestamp=datetime.utcnow().isoformat(),
                        duration_ms=duration
                    ))
            else:
                self.results.append(DiagnosticResult(
                    check_name="health_endpoint",
                    status="warning",
                    message=f"Health endpoint returned status {response.status_code}",
                    details={"status_code": response.status_code},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
                
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="health_endpoint",
                status="fail",
                message=f"Health endpoint check failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_response_times(self, agent_url: str):
        """Test response time performance"""
        start_time = time.time()
        
        try:
            response_times = []
            
            # Make multiple requests to measure performance
            for i in range(5):
                request_start = time.time()
                
                async with httpx.AsyncClient(timeout=10.0) as client:
                    response = await client.get(agent_url)
                
                request_duration = (time.time() - request_start) * 1000
                response_times.append(request_duration)
                
                await asyncio.sleep(0.1)  # Brief pause between requests
            
            total_duration = (time.time() - start_time) * 1000
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            
            # Evaluate performance
            if avg_response_time < 100:
                status = "pass"
                message = "Response times are excellent"
            elif avg_response_time < 500:
                status = "pass"
                message = "Response times are acceptable"
            elif avg_response_time < 1000:
                status = "warning"
                message = "Response times are slow"
            else:
                status = "fail"
                message = "Response times are unacceptably slow"
            
            self.results.append(DiagnosticResult(
                check_name="response_times",
                status=status,
                message=message,
                details={
                    "avg_response_time_ms": avg_response_time,
                    "max_response_time_ms": max_response_time,
                    "all_response_times_ms": response_times,
                    "requests_tested": len(response_times)
                },
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=total_duration
            ))
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="response_times",
                status="fail",
                message=f"Response time test failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_concurrent_requests(self, agent_url: str):
        """Test concurrent request handling"""
        start_time = time.time()
        
        try:
            concurrent_requests = 10
            
            async def make_request():
                async with httpx.AsyncClient(timeout=10.0) as client:
                    return await client.get(agent_url)
            
            # Make concurrent requests
            tasks = [make_request() for _ in range(concurrent_requests)]
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            duration = (time.time() - start_time) * 1000
            
            # Analyze results
            successful_requests = sum(1 for r in responses if not isinstance(r, Exception) and r.status_code == 200)
            failed_requests = concurrent_requests - successful_requests
            
            if successful_requests == concurrent_requests:
                status = "pass"
                message = "Handles concurrent requests well"
            elif successful_requests >= concurrent_requests * 0.8:
                status = "warning"
                message = "Some concurrent requests failed"
            else:
                status = "fail"
                message = "Poor concurrent request handling"
            
            self.results.append(DiagnosticResult(
                check_name="concurrent_requests",
                status=status,
                message=message,
                details={
                    "concurrent_requests": concurrent_requests,
                    "successful_requests": successful_requests,
                    "failed_requests": failed_requests,
                    "success_rate": (successful_requests / concurrent_requests) * 100
                },
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="concurrent_requests",
                status="fail",
                message=f"Concurrent request test failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_a2a_compliance(self, agent_url: str):
        """Check A2A protocol compliance"""
        start_time = time.time()
        
        try:
            # Test A2A specific endpoints and headers
            compliance_issues = []
            
            # Check for required A2A headers
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(agent_url)
            
            # Check Content-Type header
            content_type = response.headers.get("content-type", "")
            if "application/json" not in content_type.lower():
                compliance_issues.append("Missing or incorrect Content-Type header")
            
            # Check for A2A version header (if implemented)
            a2a_version = response.headers.get("x-a2a-version")
            if not a2a_version:
                compliance_issues.append("Missing A2A version header")
            
            duration = (time.time() - start_time) * 1000
            
            if not compliance_issues:
                self.results.append(DiagnosticResult(
                    check_name="a2a_compliance",
                    status="pass",
                    message="A2A protocol compliance verified",
                    details={"headers": dict(response.headers)},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
            else:
                self.results.append(DiagnosticResult(
                    check_name="a2a_compliance",
                    status="warning",
                    message="A2A protocol compliance issues found",
                    details={"issues": compliance_issues, "headers": dict(response.headers)},
                    timestamp=datetime.utcnow().isoformat(),
                    duration_ms=duration
                ))
                
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="a2a_compliance",
                status="fail",
                message=f"A2A compliance check failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_error_handling(self, agent_url: str):
        """Test error handling capabilities"""
        start_time = time.time()
        
        try:
            # Test various error conditions
            error_tests = [
                {"url": f"{agent_url}/nonexistent", "expected_status": 404},
                {"url": f"{agent_url}/invalid-method", "expected_status": [404, 405]},
            ]
            
            error_handling_results = []
            
            for test in error_tests:
                try:
                    async with httpx.AsyncClient(timeout=5.0) as client:
                        response = await client.get(test["url"])
                    
                    expected = test["expected_status"]
                    if isinstance(expected, list):
                        status_ok = response.status_code in expected
                    else:
                        status_ok = response.status_code == expected
                    
                    error_handling_results.append({
                        "test_url": test["url"],
                        "expected_status": expected,
                        "actual_status": response.status_code,
                        "correct_handling": status_ok
                    })
                    
                except Exception as e:
                    error_handling_results.append({
                        "test_url": test["url"],
                        "error": str(e),
                        "correct_handling": False
                    })
            
            duration = (time.time() - start_time) * 1000
            
            correct_handling = sum(1 for r in error_handling_results if r.get("correct_handling", False))
            total_tests = len(error_handling_results)
            
            if correct_handling == total_tests:
                status = "pass"
                message = "Error handling is correct"
            elif correct_handling >= total_tests * 0.5:
                status = "warning"
                message = "Some error handling issues"
            else:
                status = "fail"
                message = "Poor error handling"
            
            self.results.append(DiagnosticResult(
                check_name="error_handling",
                status=status,
                message=message,
                details={
                    "tests_passed": correct_handling,
                    "total_tests": total_tests,
                    "test_results": error_handling_results
                },
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="error_handling",
                status="fail",
                message=f"Error handling test failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    async def _check_security_headers(self, agent_url: str):
        """Check for security-related headers"""
        start_time = time.time()
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(agent_url)
            
            duration = (time.time() - start_time) * 1000
            
            # Check for important security headers
            security_headers = {
                "x-content-type-options": "nosniff",
                "x-frame-options": ["DENY", "SAMEORIGIN"],
                "x-xss-protection": "1; mode=block",
                "strict-transport-security": None  # Just check presence
            }
            
            header_results = {}
            security_score = 0
            
            for header, expected in security_headers.items():
                actual = response.headers.get(header)
                
                if actual:
                    if expected is None:  # Just check presence
                        header_results[header] = {"present": True, "value": actual, "correct": True}
                        security_score += 1
                    elif isinstance(expected, list):
                        correct = actual in expected
                        header_results[header] = {"present": True, "value": actual, "correct": correct}
                        if correct:
                            security_score += 1
                    else:
                        correct = actual == expected
                        header_results[header] = {"present": True, "value": actual, "correct": correct}
                        if correct:
                            security_score += 1
                else:
                    header_results[header] = {"present": False, "correct": False}
            
            total_headers = len(security_headers)
            
            if security_score == total_headers:
                status = "pass"
                message = "All security headers present and correct"
            elif security_score >= total_headers * 0.5:
                status = "warning"
                message = "Some security headers missing or incorrect"
            else:
                status = "fail"
                message = "Poor security header configuration"
            
            self.results.append(DiagnosticResult(
                check_name="security_headers",
                status=status,
                message=message,
                details={
                    "security_score": f"{security_score}/{total_headers}",
                    "header_results": header_results
                },
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.results.append(DiagnosticResult(
                check_name="security_headers",
                status="fail",
                message=f"Security header check failed: {str(e)}",
                details={"error": str(e)},
                timestamp=datetime.utcnow().isoformat(),
                duration_ms=duration
            ))
    
    def _validate_agent_card_structure(self, card_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate agent card structure"""
        required_fields = ["name", "description", "version", "skills"]
        missing_fields = [field for field in required_fields if field not in card_data]
        
        if missing_fields:
            return {
                "valid": False,
                "errors": [f"Missing required field: {field}" for field in missing_fields]
            }
        
        # Validate skills structure
        skills = card_data.get("skills", [])
        if not isinstance(skills, list):
            return {
                "valid": False,
                "errors": ["Skills must be an array"]
            }
        
        skill_errors = []
        for i, skill in enumerate(skills):
            if not isinstance(skill, dict):
                skill_errors.append(f"Skill {i}: Must be an object")
                continue
            
            skill_required = ["name", "description", "parameters", "returns"]
            skill_missing = [field for field in skill_required if field not in skill]
            
            if skill_missing:
                skill_errors.append(f"Skill {i}: Missing fields {skill_missing}")
        
        if skill_errors:
            return {
                "valid": False,
                "errors": skill_errors
            }
        
        return {
            "valid": True,
            "message": "Agent card structure is valid"
        }
    
    def _generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive diagnostic report"""
        total_checks = len(self.results)
        passed_checks = sum(1 for r in self.results if r.status == "pass")
        warning_checks = sum(1 for r in self.results if r.status == "warning")
        failed_checks = sum(1 for r in self.results if r.status == "fail")
        
        # Calculate overall health score
        health_score = (passed_checks + (warning_checks * 0.5)) / total_checks * 100
        
        # Determine overall status
        if health_score >= 90:
            overall_status = "excellent"
        elif health_score >= 75:
            overall_status = "good"
        elif health_score >= 50:
            overall_status = "fair"
        else:
            overall_status = "poor"
        
        return {
            "summary": {
                "overall_status": overall_status,
                "health_score": round(health_score, 1),
                "total_checks": total_checks,
                "passed": passed_checks,
                "warnings": warning_checks,
                "failed": failed_checks
            },
            "detailed_results": [asdict(result) for result in self.results],
            "recommendations": self._generate_recommendations(),
            "generated_at": datetime.utcnow().isoformat()
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on diagnostic results"""
        recommendations = []
        
        for result in self.results:
            if result.status == "fail":
                if result.check_name == "connectivity":
                    recommendations.append("Check network connectivity and firewall settings")
                elif result.check_name == "agent_card":
                    recommendations.append(
                        "Fix the agent card structure and expose it at "
                        "/.well-known/agent-card.json"
                    )
                elif result.check_name == "response_times":
                    recommendations.append("Optimize agent performance to reduce response times")
                elif result.check_name == "concurrent_requests":
                    recommendations.append("Improve concurrent request handling capacity")
                elif result.check_name == "security_headers":
                    recommendations.append("Add missing security headers for better protection")
            
            elif result.status == "warning":
                if result.check_name == "response_times":
                    recommendations.append("Consider optimizing response times for better performance")
                elif result.check_name == "security_headers":
                    recommendations.append("Review and improve security header configuration")
        
        return list(set(recommendations))  # Remove duplicates

async def main():
    """Demonstrate A2A diagnostic tools"""
    print("A2A Troubleshooting and Diagnostics Example")
    print("=" * 42)
    
    # Initialize diagnostics
    diagnostics = A2ADiagnostics()
    
    # Test URLs (in real scenario, these would be actual A2A agents)
    test_agents = [
        "http://localhost:8080",  # Local weather agent
        "http://weather-service:8080",  # Remote weather service
        "http://nonexistent-agent:8080"  # Non-existent agent for testing
    ]
    
    for agent_url in test_agents:
        print(f"\n{'='*20} Diagnosing {agent_url} {'='*20}")
        
        try:
            report = await diagnostics.run_full_diagnostics(agent_url)
            
            # Display summary
            summary = report["summary"]
            print(f"\nDiagnostic Summary:")
            print(f"  Overall Status: {summary['overall_status'].upper()}")
            print(f"  Health Score: {summary['health_score']}%")
            print(f"  Checks: {summary['passed']} passed, {summary['warnings']} warnings, {summary['failed']} failed")
            
            # Display failed checks
            failed_results = [r for r in report["detailed_results"] if r["status"] == "fail"]
            if failed_results:
                print(f"\n❌ Failed Checks:")
                for result in failed_results:
                    print(f"  - {result['check_name']}: {result['message']}")
            
            # Display warnings
            warning_results = [r for r in report["detailed_results"] if r["status"] == "warning"]
            if warning_results:
                print(f"\n⚠️  Warnings:")
                for result in warning_results:
                    print(f"  - {result['check_name']}: {result['message']}")
            
            # Display recommendations
            if report["recommendations"]:
                print(f"\n💡 Recommendations:")
                for rec in report["recommendations"]:
                    print(f"  - {rec}")
            
            # Save detailed report
            report_filename = f"diagnostic_report_{agent_url.replace('://', '_').replace(':', '_')}.json"
            with open(report_filename, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"\nDetailed report saved to: {report_filename}")
            
        except Exception as e:
            print(f"Diagnostic failed: {e}")
            traceback.print_exc()
        
        print("\n" + "="*60)

if __name__ == "__main__":
    asyncio.run(main())
