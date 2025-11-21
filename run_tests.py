#!/usr/bin/env python3
"""
Test runner script for the AstroEmpires Resource Scraper.
"""

import sys
import subprocess
import os


def run_tests():
    """Run all tests with proper configuration."""
    
    print("Running AstroEmpires Resource Scraper Tests")
    print("=" * 50)
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Install the package in development mode
    print("Installing package in development mode...")
    result = subprocess.run([
        sys.executable, "-m", "pip", "install", "-e", "."
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Failed to install package: {result.stderr}")
        return False
    
    print("Package installed successfully.")
    
    # Run unit tests
    print("\nRunning unit tests...")
    result = subprocess.run([
        sys.executable, "-m", "pytest", 
        "tests/unit/", 
        "-v",
        "--tb=short"
    ])
    
    unit_success = result.returncode == 0
    
    # Run integration tests
    print("\nRunning integration tests...")
    result = subprocess.run([
        sys.executable, "-m", "pytest", 
        "tests/integration/", 
        "-v",
        "--tb=short"
    ])
    
    integration_success = result.returncode == 0
    
    # Run all tests with coverage if available
    try:
        print("\nRunning tests with coverage...")
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/", 
            "--cov=src/astroempires_scraper",
            "--cov-report=term-missing",
            "--cov-report=html",
            "--cov-fail-under=80"
        ])
        
        coverage_success = result.returncode == 0
        print(f"Coverage report generated in htmlcov/index.html")
        
    except Exception as e:
        print(f"Coverage analysis failed (pytest-cov may not be installed): {e}")
        coverage_success = True  # Don't fail if coverage tool isn't available
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary:")
    print(f"Unit Tests: {'✓ PASSED' if unit_success else '✗ FAILED'}")
    print(f"Integration Tests: {'✓ PASSED' if integration_success else '✗ FAILED'}")
    print(f"Coverage: {'✓ PASSED' if coverage_success else '✗ FAILED'}")
    
    overall_success = unit_success and integration_success and coverage_success
    print(f"\nOverall: {'✓ ALL TESTS PASSED' if overall_success else '✗ SOME TESTS FAILED'}")
    
    return overall_success


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
