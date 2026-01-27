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

    def test_comprehensive_data_seeding(self):
        """Test the new comprehensive data seeding endpoint"""
        print("\n🌱 Testing Comprehensive Data Seeding...")
        
        success, response = self.run_test(
            "Seed Comprehensive Data",
            "POST",
            "seed-comprehensive-data",
            200
        )
        
        if success:
            new_affairs = response.get('new_affairs_added', 0)
            total_affairs = response.get('total_affairs', 0)
            self.log_test("Comprehensive Data Seeded", True, f"Added {new_affairs} new affairs, total: {total_affairs}")
        
        return success

    def test_2026_january_affairs(self):
        """Test that January 2026 has exactly 6 current affairs"""
        print("\n📅 Testing January 2026 Current Affairs...")
        
        success, affairs = self.run_test(
            "Get January 2026 Affairs",
            "GET",
            "current-affairs",
            200,
            params={"month": 1, "year": 2026}
        )
        
        if success:
            count = len(affairs)
            expected = 6
            if count == expected:
                self.log_test("January 2026 Count Correct", True, f"Found {count} affairs as expected")
            else:
                self.log_test("January 2026 Count Correct", False, f"Expected {expected}, found {count}")
        
        return success

    def test_2025_all_months_coverage(self):
        """Test that all 12 months of 2025 have current affairs"""
        print("\n📆 Testing 2025 Monthly Coverage...")
        
        months_with_data = 0
        total_2025_affairs = 0
        
        for month in range(1, 13):
            success, affairs = self.run_test(
                f"Get 2025 Month {month} Affairs",
                "GET", 
                "current-affairs",
                200,
                params={"month": month, "year": 2025}
            )
            
            if success and len(affairs) > 0:
                months_with_data += 1
                total_2025_affairs += len(affairs)
                self.log_test(f"Month {month} Has Data", True, f"Found {len(affairs)} affairs")
            else:
                self.log_test(f"Month {month} Has Data", False, "No affairs found")
        
        if months_with_data == 12:
            self.log_test("All 2025 Months Covered", True, f"All 12 months have data, total: {total_2025_affairs}")
        else:
            self.log_test("All 2025 Months Covered", False, f"Only {months_with_data}/12 months have data")
        
        return months_with_data == 12

    def test_total_affairs_count(self):
        """Test that total current affairs count is around 52 (12 original + 40 new)"""
        print("\n🔢 Testing Total Affairs Count...")
        
        success, affairs = self.run_test(
            "Get All Affairs Count",
            "GET",
            "current-affairs",
            200,
            params={"limit": 500}
        )
        
        if success:
            count = len(affairs)
            expected_min = 50  # Allow some flexibility
            expected_max = 60
            
            if expected_min <= count <= expected_max:
                self.log_test("Total Affairs Count", True, f"Found {count} affairs (within expected range)")
            else:
                self.log_test("Total Affairs Count", False, f"Found {count} affairs, expected {expected_min}-{expected_max}")
        
        return success

    def test_year_2026_filtering(self):
        """Test filtering by year 2026 works correctly"""
        print("\n🗓️ Testing 2026 Year Filter...")
        
        success, affairs = self.run_test(
            "Filter by Year 2026",
            "GET",
            "current-affairs", 
            200,
            params={"year": 2026}
        )
        
        if success:
            count = len(affairs)
            # Should have 6 affairs for January 2026
            if count >= 6:
                self.log_test("2026 Filter Working", True, f"Found {count} affairs for 2026")
                
                # Verify all returned affairs are from 2026
                all_2026 = all(affair.get('year') == 2026 for affair in affairs)
                if all_2026:
                    self.log_test("2026 Filter Accuracy", True, "All returned affairs are from 2026")
                else:
                    self.log_test("2026 Filter Accuracy", False, "Some affairs not from 2026")
            else:
                self.log_test("2026 Filter Working", False, f"Expected at least 6 affairs, found {count}")
        
        return success

    def run_all_tests(self):
        """Run all API tests including new feature tests"""
        print("🚀 Starting Current Affairs API Testing...")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Initialize data first
        self.test_initialize_data()
        
        # Test comprehensive data seeding (new feature)
        self.test_comprehensive_data_seeding()
        
        # Test basic endpoints
        self.test_categories_api()
        self.test_regions_api() 
        self.test_current_affairs_api()
        
        # Test new feature requirements
        self.test_total_affairs_count()
        self.test_2026_january_affairs()
        self.test_2025_all_months_coverage()
        self.test_year_2026_filtering()
        
        # Test existing functionality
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