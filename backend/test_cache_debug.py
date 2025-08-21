#!/usr/bin/env python3
"""
Debug script for cache initialization issues.
"""

import asyncio
import sys
import traceback

async def test_cache_manager():
    """Test cache manager initialization."""
    try:
        from app.core.cache import get_cache_manager
        
        print("🔍 Testing cache manager initialization...")
        cache = get_cache_manager()
        
        if cache is None:
            print("❌ Cache manager is None!")
            return False
            
        print(f"✅ Cache manager initialized: {type(cache)}")
        
        # Test basic operations
        print("\n🔍 Testing cache operations...")
        
        # Try to set a value
        await cache.set("test_key", "test_value", ttl=60)
        print("✅ Set operation successful")
        
        # Try to get a value
        value = await cache.get("test_key")
        print(f"✅ Get operation successful: {value}")
        
        # Try to delete a value
        await cache.delete("test_key")
        print("✅ Delete operation successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing cache: {str(e)}")
        traceback.print_exc()
        return False

async def test_reporting_service_with_cache():
    """Test ReportingService initialization with cache."""
    try:
        from app.core.database import AsyncSessionLocal
        from app.services.reporting_service import ReportingService
        
        print("\n🔍 Testing ReportingService initialization...")
        
        async with AsyncSessionLocal() as session:
            service = ReportingService(session)
            
            if service.cache is None:
                print("❌ ReportingService cache is None!")
                return False
                
            print(f"✅ ReportingService initialized with cache: {type(service.cache)}")
            
            # Try to use get_dashboard_aggregations which uses cache
            print("\n🔍 Testing dashboard aggregations with cache...")
            result = await service.get_dashboard_aggregations()
            
            print(f"✅ Dashboard aggregations successful")
            print(f"  Keys: {list(result.keys())}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error testing ReportingService: {str(e)}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Cache Initialization Debug")
    print("=" * 60)
    
    # Test cache manager
    asyncio.run(test_cache_manager())
    
    # Test reporting service with cache
    asyncio.run(test_reporting_service_with_cache())