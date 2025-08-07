#!/usr/bin/env python3
"""
Test runner for the enhanced legal document processing system.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_tests():
    """Run all tests for the system."""
    print("🧪 Running Enhanced Legal Document Processing System Tests")
    print("=" * 60)
    
    # Set up environment
    os.environ['PYTHONPATH'] = str(Path(__file__).parent)
    
    # Test commands to run
    test_commands = [
        {
            'name': 'Backend Unit Tests',
            'command': ['python', '-m', 'pytest', 'backend/tests/', '-v', '--tb=short'],
            'description': 'Testing core backend functionality'
        },
        {
            'name': 'Services Agreement Script Tests',
            'command': ['python', '-m', 'pytest', 'backend/tests/test_services_agreement_script.py', '-v'],
            'description': 'Testing services agreement processing script'
        },
        {
            'name': 'Section Identifier Tests',
            'command': ['python', '-c', """
import sys
sys.path.append('backend')
from utils.enhanced_section_identifier import LegalSectionIdentifier
identifier = LegalSectionIdentifier()
print('✅ Section Identifier: OK')
"""],
            'description': 'Testing section identification system'
        },
        {
            'name': 'Document Processor Tests',
            'command': ['python', '-c', """
import sys
sys.path.append('backend')
from utils.enhanced_document_processor import EnhancedDocumentProcessor
print('✅ Document Processor: OK')
"""],
            'description': 'Testing document processing system'
        }
    ]
    
    results = []
    
    for test in test_commands:
        print(f"\n🔍 {test['name']}")
        print(f"📝 {test['description']}")
        print("-" * 40)
        
        try:
            result = subprocess.run(
                test['command'],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                print(f"✅ {test['name']}: PASSED")
                results.append((test['name'], True, ''))
            else:
                print(f"❌ {test['name']}: FAILED")
                print(f"Error: {result.stderr}")
                results.append((test['name'], False, result.stderr))
                
        except subprocess.TimeoutExpired:
            print(f"⏰ {test['name']}: TIMEOUT")
            results.append((test['name'], False, 'Test timed out'))
        except Exception as e:
            print(f"💥 {test['name']}: ERROR - {str(e)}")
            results.append((test['name'], False, str(e)))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    for name, success, error in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{name}: {status}")
        if not success and error:
            print(f"   Error: {error[:100]}...")
    
    print(f"\n📈 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return 1

def run_integration_test():
    """Run a basic integration test."""
    print("\n🔧 Running Integration Test")
    print("-" * 40)
    
    try:
        # Test services agreement processor script
        test_command = [
            'python', 'services_agreement_processor.py',
            '--create-config', 'test_config_sample.json'
        ]
        
        result = subprocess.run(test_command, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Integration test: Configuration creation works")
            
            # Clean up
            if os.path.exists('test_config_sample.json'):
                os.remove('test_config_sample.json')
                
            return True
        else:
            print(f"❌ Integration test failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"💥 Integration test error: {str(e)}")
        return False

def main():
    """Main test runner function."""
    print("🚀 Enhanced Legal Document Processing System")
    print("   Test Runner v2.0")
    print()
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher required")
        return 1
    
    print(f"🐍 Python version: {sys.version}")
    
    # Run main tests
    test_result = run_tests()
    
    # Run integration test
    integration_result = run_integration_test()
    
    # Final result
    if test_result == 0 and integration_result:
        print("\n🎊 ALL TESTS COMPLETED SUCCESSFULLY!")
        print("The Enhanced Legal Document Processing System is ready to use.")
        return 0
    else:
        print("\n⚠️  SOME TESTS FAILED")
        print("Please review the errors and fix any issues before using the system.")
        return 1

if __name__ == "__main__":
    sys.exit(main())