#!/usr/bin/env python3
"""
Debug script for dashboard aggregation issues.
"""

import asyncio
import sys
import traceback
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Database configuration
DATABASE_URL = "postgresql+asyncpg://poolman_admin:poolman_dev@localhost:5432/poolman_db"

async def test_order_query():
    """Test the problematic order status query."""
    engine = create_async_engine(DATABASE_URL, echo=True)
    async_session_maker = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_maker() as session:
        try:
            # Test the query that might be failing
            query = text("""
                SELECT 
                    status,
                    COUNT(order_id) as count,
                    SUM(order_amount) as total_amount,
                    AVG(order_amount) as avg_amount
                FROM orders
                GROUP BY status
            """)
            
            result = await session.execute(query)
            rows = result.fetchall()
            
            print("\n✅ Query executed successfully!")
            print(f"Found {len(rows)} status groups")
            
            for row in rows:
                print(f"  Status: {row.status}, Count: {row.count}, Total: {row.total_amount}")
                
        except Exception as e:
            print(f"\n❌ Query failed: {str(e)}")
            traceback.print_exc()
        finally:
            await engine.dispose()

async def test_dashboard_aggregation():
    """Test dashboard aggregation queries."""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session_maker = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session_maker() as session:
        try:
            # Test contract statistics query
            print("\n🔍 Testing contract statistics...")
            contract_query = text("""
                SELECT 
                    COUNT(contract_id) as total,
                    SUM(CASE WHEN is_active = true AND is_archived = false THEN 1 ELSE 0 END) as active,
                    SUM(frame_amount) as total_frame,
                    SUM(utilized_amount) as total_utilized
                FROM contracts
            """)
            
            result = await session.execute(contract_query)
            row = result.fetchone()
            print(f"  Contracts - Total: {row.total}, Active: {row.active}")
            print(f"  Frame: {row.total_frame}, Utilized: {row.total_utilized}")
            
            # Test order statistics query - with potential fix
            print("\n🔍 Testing order statistics...")
            order_query = text("""
                SELECT 
                    status,
                    COUNT(*) as count
                FROM orders
                GROUP BY status
            """)
            
            result = await session.execute(order_query)
            rows = result.fetchall()
            print(f"  Found {len(rows)} order statuses")
            
            # Test partner statistics query
            print("\n🔍 Testing partner statistics...")
            partner_query = text("""
                SELECT 
                    COUNT(partner_id) as total,
                    SUM(CASE WHEN is_active = true THEN 1 ELSE 0 END) as active
                FROM partners
            """)
            
            result = await session.execute(partner_query)
            row = result.fetchone()
            print(f"  Partners - Total: {row.total}, Active: {row.active}")
            
            print("\n✅ All queries successful!")
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            traceback.print_exc()
        finally:
            await engine.dispose()

async def test_specific_aggregation_methods():
    """Test the specific aggregation helper methods."""
    from app.core.database import AsyncSessionLocal
    from app.services.reporting_service import ReportingService
    from datetime import date, datetime
    
    async with AsyncSessionLocal() as session:
        service = ReportingService(session)
        
        try:
            print("\n🔍 Testing _get_contract_statistics...")
            start_date = date(2025, 8, 1)
            end_date = date.today()
            stats = await service._get_contract_statistics(start_date, end_date)
            print(f"  Contract stats: {stats}")
            
        except Exception as e:
            print(f"  ❌ Contract statistics failed: {str(e)}")
            
        try:
            print("\n🔍 Testing _get_order_statistics...")
            stats = await service._get_order_statistics(start_date, end_date)
            print(f"  Order stats: {stats}")
            
        except Exception as e:
            print(f"  ❌ Order statistics failed: {str(e)}")
            traceback.print_exc()
            
        try:
            print("\n🔍 Testing _get_partner_statistics...")
            stats = await service._get_partner_statistics()
            print(f"  Partner stats: {stats}")
            
        except Exception as e:
            print(f"  ❌ Partner statistics failed: {str(e)}")

if __name__ == "__main__":
    print("=" * 60)
    print("Dashboard Aggregation Debug")
    print("=" * 60)
    
    asyncio.run(test_order_query())
    asyncio.run(test_dashboard_aggregation())
    asyncio.run(test_specific_aggregation_methods())