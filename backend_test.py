import requests
import sys
import json
from datetime import datetime

class CurrentAffairsAPITester:
    def __init__(self, base_url="https://affairsplus.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f", Expected: {expected_status}"
                if response.text:
                    try:
                        error_data = response.json()
                        details += f", Error: {error_data.get('detail', 'Unknown error')}"
                    except:
                        details += f", Response: {response.text[:100]}"

            self.log_test(name, success, details)
            return success, response.json() if success and response.text else {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_initialize_data(self):
        """Test data initialization"""
        print("\n🔧 Testing Data Initialization...")
        success, response = self.run_test(
            "Initialize Sample Data",
            "POST",
            "initialize-data",
            200
        )
        return success

    def test_categories_api(self):
        """Test categories endpoints"""
        print("\n📂 Testing Categories API...")
        
        # Get categories
        success, categories = self.run_test(
            "Get Categories",
            "GET", 
            "categories",
            200
        )
        
        if success and len(categories) > 0:
            self.log_test("Categories Data Available", True, f"Found {len(categories)} categories")
        else:
            self.log_test("Categories Data Available", False, "No categories found")
        
        return success

    def test_regions_api(self):
        """Test regions endpoints"""
        print("\n🗺️ Testing Regions API...")
        
        # Get regions
        success, regions = self.run_test(
            "Get Regions",
            "GET",
            "regions", 
            200
        )
        
        if success and len(regions) > 0:
            self.log_test("Regions Data Available", True, f"Found {len(regions)} regions")
        else:
            self.log_test("Regions Data Available", False, "No regions found")
            
        return success

    def test_current_affairs_api(self):
        """Test current affairs CRUD operations"""
        print("\n📰 Testing Current Affairs API...")
        
        # Get all current affairs
        success, affairs = self.run_test(
            "Get All Current Affairs",
            "GET",
            "current-affairs",
            200
        )
        
        if not success:
            return False
            
        if len(affairs) > 0:
            self.log_test("Current Affairs Data Available", True, f"Found {len(affairs)} affairs")
            
            # Test get single affair
            first_affair = affairs[0]
            success, affair_detail = self.run_test(
                "Get Single Current Affair",
                "GET",
                f"current-affairs/{first_affair['id']}",
                200
            )
            
            if success:
                self.log_test("Single Affair Details", True, f"Retrieved affair: {affair_detail.get('title', 'Unknown')[:50]}")
        else:
            self.log_test("Current Affairs Data Available", False, "No current affairs found")
            
        return success

    def test_filtering(self):
        """Test filtering functionality"""
        print("\n🔍 Testing Filter Functionality...")
        
        # Test month filter
        success, filtered = self.run_test(
            "Filter by Month (January)",
            "GET",
            "current-affairs",
            200,
            params={"month": 1}
        )
        
        if success:
            self.log_test("Month Filter Working", True, f"Found {len(filtered)} affairs for January")
        
        # Test year filter
        success, filtered = self.run_test(
            "Filter by Year (2025)",
            "GET", 
            "current-affairs",
            200,
            params={"year": 2025}
        )
        
        if success:
            self.log_test("Year Filter Working", True, f"Found {len(filtered)} affairs for 2025")
        
        # Test importance filter
        success, filtered = self.run_test(
            "Filter by Importance (High)",
            "GET",
            "current-affairs", 
            200,
            params={"importance": "High"}
        )
        
        if success:
            self.log_test("Importance Filter Working", True, f"Found {len(filtered)} high importance affairs")
        
        # Test combined filters
        success, filtered = self.run_test(
            "Combined Filters (Month + Year)",
            "GET",
            "current-affairs",
            200,
            params={"month": 1, "year": 2025}
        )
        
        if success:
            self.log_test("Combined Filters Working", True, f"Found {len(filtered)} affairs with combined filters")
            
        return success

    def test_crud_operations(self):
        """Test Create, Update, Delete operations"""
        print("\n✏️ Testing CRUD Operations...")
        
        # First get regions and categories for creating new affair
        _, regions = self.run_test("Get Regions for CRUD", "GET", "regions", 200)
        _, categories = self.run_test("Get Categories for CRUD", "GET", "categories", 200)
        
        if not regions or not categories:
            self.log_test("CRUD Prerequisites", False, "Missing regions or categories data")
            return False
        
        # Create new current affair
        test_affair = {
            "title": "Test Current Affair for API Testing",
            "short_description": "This is a test current affair created during API testing to verify CRUD operations work correctly.",
            "date": "2025-08-15",
            "month": 8,
            "year": 2025,
            "region_id": regions[0]["id"],
            "category_id": categories[0]["id"],
            "importance": "Medium",
            "source": "API Test"
        }
        
        success, created_affair = self.run_test(
            "Create New Current Affair",
            "POST",
            "current-affairs",
            200,
            data=test_affair
        )
        
        if not success:
            return False
            
        affair_id = created_affair.get("id")
        if not affair_id:
            self.log_test("Create Affair ID", False, "No ID returned from create")
            return False
            
        self.log_test("Create Affair Success", True, f"Created affair with ID: {affair_id}")
        
        # Update the affair
        update_data = {
            "title": "Updated Test Current Affair",
            "importance": "High"
        }
        
        success, updated_affair = self.run_test(
            "Update Current Affair",
            "PUT",
            f"current-affairs/{affair_id}",
            200,
            data=update_data
        )
        
        if success:
            self.log_test("Update Affair Success", True, f"Updated title: {updated_affair.get('title', 'Unknown')}")
        
        # Delete the affair
        success, _ = self.run_test(
            "Delete Current Affair",
            "DELETE",
            f"current-affairs/{affair_id}",
            200
        )
        
        if success:
            self.log_test("Delete Affair Success", True, "Test affair deleted successfully")
        
        # Verify deletion
        success, _ = self.run_test(
            "Verify Affair Deleted",
            "GET",
            f"current-affairs/{affair_id}",
            404
        )
        
        if success:
            self.log_test("Verify Deletion", True, "Affair properly deleted (404 returned)")
            
        return success

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Current Affairs API Testing...")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Initialize data first
        self.test_initialize_data()
        
        # Test all endpoints
        self.test_categories_api()
        self.test_regions_api() 
        self.test_current_affairs_api()
        self.test_filtering()
        self.test_crud_operations()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️ Some tests failed. Check details above.")
            return False

def main():
    tester = CurrentAffairsAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())