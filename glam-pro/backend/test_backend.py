"""
Test script to verify Django backend is working correctly.
"""
import requests
import json
from colorama import init, Fore, Style

init(autoreset=True)

BASE_URL = "http://127.0.0.1:8001"

def test_endpoint(name, url):
    """Test an API endpoint and print results."""
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print(f"\n{Fore.GREEN}✓ {name}{Style.RESET_ALL}")
        print(f"  URL: {url}")
        print(f"  Status: {response.status_code}")
        print(f"  Count: {len(data)} items")
        
        if data:
            print(f"  Sample: {json.dumps(data[0] if isinstance(data, list) else data, indent=2)[:200]}...")
        
        return True, len(data)
    except requests.exceptions.ConnectionError:
        print(f"\n{Fore.RED}✗ {name}{Style.RESET_ALL}")
        print(f"  URL: {url}")
        print(f"  Error: Cannot connect to server. Is Django running on port 8001?")
        return False, 0
    except requests.exceptions.HTTPError as e:
        print(f"\n{Fore.RED}✗ {name}{Style.RESET_ALL}")
        print(f"  URL: {url}")
        print(f"  Error: HTTP {e.response.status_code}")
        print(f"  Response: {e.response.text[:200]}")
        return False, 0
    except Exception as e:
        print(f"\n{Fore.RED}✗ {name}{Style.RESET_ALL}")
        print(f"  URL: {url}")
        print(f"  Error: {str(e)}")
        return False, 0

def main():
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Django Backend API Tests{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    
    tests = [
        ("Concerns API", f"{BASE_URL}/api/config/concerns/"),
        ("Sponsors API", f"{BASE_URL}/api/config/sponsors/"),
        ("Products API", f"{BASE_URL}/api/config/products/"),
        ("Health Check", f"{BASE_URL}/health/"),
    ]
    
    results = []
    for name, url in tests:
        success, count = test_endpoint(name, url)
        results.append((name, success, count))
    
    # Summary
    print(f"\n{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Test Summary{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    
    for name, success, count in results:
        status = f"{Fore.GREEN}PASS" if success else f"{Fore.RED}FAIL"
        print(f"  {status}{Style.RESET_ALL} - {name} ({count} items)")
    
    print(f"\n{Fore.CYAN}Total: {passed}/{total} tests passed{Style.RESET_ALL}")
    
    if passed == total:
        print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}✓ All tests passed! Django backend is working correctly.{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Next Steps:{Style.RESET_ALL}")
        print(f"  1. Open Django Admin: {BASE_URL}/admin/")
        print(f"     Username: admin")
        print(f"     Password: changeme")
        print(f"  2. View data in phpMyAdmin")
        print(f"  3. Start FastAPI service to complete the architecture")
    else:
        print(f"\n{Fore.RED}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.RED}✗ Some tests failed. Check Django server logs.{Style.RESET_ALL}")
        print(f"{Fore.RED}{'='*60}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
