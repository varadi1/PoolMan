#!/usr/bin/env python3
"""
Test schema validation for order status report.
"""

import asyncio
import json
from datetime import date
from app.core.database import AsyncSessionLocal
from app.services.reporting_service import ReportingService
from app.schemas.reporting import OrderStatusReport

async def test_order_status_schema():
    """Test if the service output matches the schema."""
    async with AsyncSessionLocal() as session:
        service = ReportingService(session)
        
        # Get the raw service output
        print("🔍 Getting order status distribution from service...")
        result = await service.get_order_status_distribution()
        
        print("\n📦 Service output structure:")
        print(f"Keys: {list(result.keys())}")
        
        print("\n📊 Distribution structure:")
        if "distribution" in result:
            dist = result["distribution"]
            print(f"  Distribution keys: {list(dist.keys()) if dist else 'None'}")
            if dist:
                for status, data in dist.items():
                    print(f"  {status}: {list(data.keys())}")
        
        print("\n📈 Summary structure:")
        if "summary" in result:
            summary = result["summary"]
            print(f"  Summary keys: {list(summary.keys()) if summary else 'None'}")
        
        print("\n📋 Metadata structure:")
        if "metadata" in result:
            metadata = result["metadata"]
            print(f"  Metadata keys: {list(metadata.keys()) if metadata else 'None'}")
        
        # Try to validate with Pydantic schema
        print("\n🔍 Validating with Pydantic schema...")
        try:
            report = OrderStatusReport(**result)
            print("✅ Validation successful!")
            print(f"  Report type: {type(report)}")
        except Exception as e:
            print(f"❌ Validation failed: {str(e)}")
            print("\n📝 Full service output:")
            print(json.dumps(result, indent=2, default=str))

if __name__ == "__main__":
    print("=" * 60)
    print("Order Status Schema Validation Test")
    print("=" * 60)
    
    asyncio.run(test_order_status_schema())