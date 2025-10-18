#!/usr/bin/env python3
"""
Specific test to verify if the KPI issue has been resolved
"""

import sys
import traceback

def test_kpis():
    """Tests the get_kpis_dashboard function"""
    
    print("Testing get_kpis_dashboard function...")
    
    try:
        # Import the database manager
        from utils.db_manager import db_manager
        print("✅ db_manager import: OK")
        
        # Test the get_kpis_dashboard function
        kpis = db_manager.get_kpis_dashboard()
        print("✅ Function execution: OK")
        
        # Check if KPIs were returned correctly
        print(f"KPIs returned: {kpis}")
        
        # Check value types
        for key, value in kpis.items():
            print(f"   {key}: {value} (tipo: {type(value)})")
        
        # Check if there are no None values
        none_values = [k for k, v in kpis.items() if v is None]
        if none_values:
            print(f"❌ None values found: {none_values}")
            return False
        
        print("✅ All KPIs are correct!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing KPIs: {str(e)}")
        print(f"Error type: {type(e)}")
        print("Full traceback:")
        traceback.print_exc()
        return False

def test_home_callback():
    """Tests the home page callback"""
    
    print("\n Testing home page callback...")
    
    try:
        from pages.home import update_kpi_cards
        print("✅ Callback import: OK")
        
        # Simulate callback call
        result = update_kpi_cards(0)
        print("✅ Callback execution: OK")
        print(f"Callback result: {type(result)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing callback: {str(e)}")
        print(f"Error type: {type(e)}")
        print("Full traceback:")
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    
    print("ClinicCare - KPI Fix Test")
    print("=" * 50)
    
    # Test 1: get_kpis_dashboard function
    test1_ok = test_kpis()
    
    # Test 2: Home page callback
    test2_ok = test_home_callback()
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY:")
    print(f"   get_kpis_dashboard function: {'✅ OK' if test1_ok else '❌ FAILED'}")
    print(f"   Home page callback: {'✅ OK' if test2_ok else '❌ FAILED'}")
    
    if test1_ok and test2_ok:
        print("\n ALL TESTS PASSED!")
        print("✅ The KPI issue has been RESOLVED!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED!")
        print("Further corrections are needed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
