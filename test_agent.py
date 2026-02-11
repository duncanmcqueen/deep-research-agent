#!/usr/bin/env python3
"""
Test suite for DeepResearch AI Agent
"""

import sys
import os
import json
from datetime import datetime

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from deep_research_agent import DeepResearchAgent, ResearchFinding, ResearchReport


class TestRunner:
    """Simple test runner for the research agent"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []
    
    def test(self, name, condition, message=""):
        """Run a single test"""
        if condition:
            print(f"  ✅ {name}")
            self.passed += 1
            self.tests.append((name, True, ""))
        else:
            print(f"  ❌ {name}")
            if message:
                print(f"     Error: {message}")
            self.failed += 1
            self.tests.append((name, False, message))
    
    def run_all_tests(self):
        """Execute full test suite"""
        print("\n" + "="*60)
        print("🧪 DeepResearch AI Agent - Test Suite")
        print("="*60)
        
        # Test 1: Agent Initialization
        print("\n📦 Test Group: Agent Initialization")
        try:
            agent = DeepResearchAgent()
            self.test("Agent creates successfully", True)
            self.test("Agent has search client", hasattr(agent, 'search_client'))
            self.test("Agent has memory initialized", isinstance(agent.research_memory, list))
        except Exception as e:
            self.test("Agent creates successfully", False, str(e))
        
        # Test 2: Query Generation
        print("\n🔍 Test Group: Query Generation")
        try:
            agent = DeepResearchAgent()
            queries = agent._generate_research_queries("test topic", depth=3)
            self.test("Generates correct number of queries", len(queries) == 3)
            self.test("Primary query is first", queries[0] == "test topic")
            self.test("Queries are unique", len(set(queries)) == len(queries))
        except Exception as e:
            self.test("Query generation", False, str(e))
        
        # Test 3: Search and Extraction
        print("\n🌐 Test Group: Search and Extraction")
        try:
            agent = DeepResearchAgent()
            findings = agent._search_and_extract("ai trends")
            self.test("Returns findings list", isinstance(findings, list))
            self.test("Findings not empty", len(findings) > 0)
            if findings:
                self.test("Findings have correct structure", 
                         hasattr(findings[0], 'source') and hasattr(findings[0], 'snippet'))
                self.test("Relevance score exists", hasattr(findings[0], 'relevance_score'))
        except Exception as e:
            self.test("Search extraction", False, str(e))
        
        # Test 4: Full Research Workflow
        print("\n🔄 Test Group: Full Research Workflow")
        try:
            agent = DeepResearchAgent()
            report = agent.research("ai agents", depth=2)
            self.test("Returns ResearchReport object", isinstance(report, ResearchReport))
            self.test("Report has topic", hasattr(report, 'topic') and report.topic == "ai agents")
            self.test("Report has timestamp", hasattr(report, 'generated_at'))
            self.test("Report has findings", hasattr(report, 'key_findings') and len(report.key_findings) > 0)
            self.test("Report has sources", hasattr(report, 'sources') and len(report.sources) > 0)
            self.test("Confidence score in range", 0 <= report.confidence_score <= 1)
        except Exception as e:
            self.test("Full research workflow", False, str(e))
        
        # Test 5: Report Saving
        print("\n💾 Test Group: Report Persistence")
        try:
            agent = DeepResearchAgent()
            report = agent.research("test", depth=1)
            filepath = agent.save_report(report, output_dir="test_reports")
            self.test("Report file created", os.path.exists(filepath))
            
            # Verify JSON structure
            with open(filepath, 'r') as f:
                data = json.load(f)
            self.test("Valid JSON saved", True)
            self.test("JSON has required fields", 
                     all(k in data for k in ['topic', 'key_findings', 'sources', 'confidence_score']))
            
            # Cleanup
            os.remove(filepath)
            os.rmdir("test_reports")
        except Exception as e:
            self.test("Report saving", False, str(e))
        
        # Test 6: Edge Cases
        print("\n⚠️  Test Group: Edge Cases")
        try:
            agent = DeepResearchAgent()
            
            # Empty findings should still work
            empty_report = agent._synthesize_report("empty test", [])
            self.test("Handles empty findings gracefully", 
                     empty_report.confidence_score == 0.6)
            
            # Single finding
            single_finding = [ResearchFinding("q", "s", "t", "snippet", 0.9)]
            single_report = agent._synthesize_report("single test", single_finding)
            self.test("Handles single finding", len(single_report.key_findings) >= 1)
            
        except Exception as e:
            self.test("Edge cases", False, str(e))
        
        # Print Summary
        print("\n" + "="*60)
        print("📊 TEST SUMMARY")
        print("="*60)
        total = self.passed + self.failed
        print(f"  Total Tests: {total}")
        print(f"  ✅ Passed: {self.passed}")
        print(f"  ❌ Failed: {self.failed}")
        print(f"  📈 Success Rate: {(self.passed/total)*100:.1f}%")
        print("="*60)
        
        return self.failed == 0


def test_cli():
    """Test CLI functionality"""
    print("\n🖥️  Test Group: CLI Interface")
    
    # Test with command line args
    import subprocess
    result = subprocess.run(
        ["python3", "deep_research_agent.py", "ai trends test"],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    success = result.returncode == 0
    print(f"  {'✅' if success else '❌'} CLI execution")
    
    if not success:
        print(f"     stdout: {result.stdout[:200]}")
        print(f"     stderr: {result.stderr[:200]}")
    
    return success


if __name__ == "__main__":
    runner = TestRunner()
    unit_tests_pass = runner.run_all_tests()
    
    # Run CLI test
    cli_pass = test_cli()
    
    # Final result
    print("\n" + "="*60)
    if unit_tests_pass and cli_pass:
        print("🎉 ALL TESTS PASSED! Agent is ready for deployment.")
        print("="*60)
        sys.exit(0)
    else:
        print("⚠️  SOME TESTS FAILED. Review output above.")
        print("="*60)
        sys.exit(1)
