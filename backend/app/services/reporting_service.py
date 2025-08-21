"""
Reporting service for contract utilization analytics and dashboard data.

This service provides comprehensive reporting capabilities including:
- Contract utilization reports with frame vs utilized amounts
- Order status distribution analytics
- Partner performance metrics
- Excel export generation with Hungarian formatting
- Dashboard aggregation queries with caching
- Flexible filtering and pagination support
"""

from typing import List, Optional, Dict, Any, Union, Tuple
from datetime import datetime, date, timedelta
from decimal import Decimal
from uuid import UUID
import io
from collections import defaultdict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, distinct, case, text
from sqlalchemy.orm import selectinload
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import PieChart, BarChart, Reference
from openpyxl.chart.series import DataPoint

from app.models.contract import Contract
from app.models.order import Order, OrderStatus
from app.models.partner import Partner
from app.models.guest_user import GuestUser
from app.models.audit_log import AuditLog
from app.models.template import Template
from app.core.cache import get_cache_manager
from app.schemas.contract import ContractUtilizationReport


class ReportingService:
    """Service for generating reports and analytics."""
    
    # Hungarian translations for report headers and labels
    HUNGARIAN_LABELS = {
        # Report titles
        "contract_utilization": "Szerződés kihasználtság jelentés",
        "order_status": "Megrendelés státusz jelentés",
        "partner_performance": "Partner teljesítmény jelentés",
        "dashboard_summary": "Vezérlőpult összesítő",
        "financial_report": "Pénzügyi jelentés",
        
        # Column headers
        "contract_number": "Szerződésszám",
        "contract_title": "Szerződés megnevezése",
        "partner_name": "Partner neve",
        "frame_amount": "Keretösszeg (HUF)",
        "utilized_amount": "Felhasznált összeg (HUF)",
        "remaining_amount": "Fennmaradó összeg (HUF)",
        "utilization_percentage": "Kihasználtság (%)",
        "start_date": "Kezdés dátuma",
        "end_date": "Lejárat dátuma",
        "days_remaining": "Hátralévő napok",
        "status": "Státusz",
        "order_count": "Megrendelések száma",
        "completed_orders": "Teljesített megrendelések",
        "pending_orders": "Folyamatban lévő megrendelések",
        
        # Order fields
        "order_number": "Megrendelés szám",
        "order_title": "Megrendelés megnevezése",
        "order_amount": "Megrendelés összege (HUF)",
        "order_date": "Megrendelés dátuma",
        "deadline": "Határidő",
        "order_status": "Megrendelés státusza",
        "delay_days": "Késedelmi napok",
        "penalty_amount": "Kötbér összege (HUF)",
        
        # Partner fields
        "partner_code": "Partner kód",
        "tax_number": "Adószám",
        "active_contracts": "Aktív szerződések",
        "total_contract_value": "Összes szerződés értéke",
        "total_orders": "Összes megrendelés",
        "completion_rate": "Teljesítési arány (%)",
        
        # Status values
        "active": "Aktív",
        "inactive": "Inaktív",
        "expired": "Lejárt",
        "archived": "Archivált",
        "nearly_exhausted": "Majdnem kimerült",
        "draft": "Tervezet",
        "sent": "Elküldve",
        "in_progress": "Folyamatban",
        "completed": "Teljesítve",
        "paid": "Kifizetve",
        "closed": "Lezárva",
        "cancelled": "Törölve",
        
        # Summary labels
        "total": "Összesen",
        "average": "Átlag",
        "minimum": "Minimum",
        "maximum": "Maximum",
        "count": "Darabszám",
        "sum": "Összeg",
        "percentage": "Százalék",
        
        # Time periods
        "today": "Ma",
        "this_week": "Ez a hét",
        "this_month": "Ez a hónap",
        "this_quarter": "Ez a negyedév",
        "this_year": "Ez az év",
        "last_30_days": "Elmúlt 30 nap",
        "last_90_days": "Elmúlt 90 nap",
        
        # Report metadata
        "generated_at": "Létrehozva",
        "generated_by": "Készítette",
        "report_period": "Jelentési időszak",
        "filter_criteria": "Szűrési feltételek",
        "page": "Oldal",
        "total_pages": "Összes oldal",
        "records": "Rekordok",
        "no_data": "Nincs adat"
    }
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.cache = get_cache_manager()
    
    def _translate(self, key: str) -> str:
        """Translate a label to Hungarian."""
        return self.HUNGARIAN_LABELS.get(key, key)
    
    def _format_date(self, date_value: Optional[Union[date, datetime]]) -> str:
        """Format date in Hungarian format (YYYY.MM.DD)."""
        if not date_value:
            return "-"
        if isinstance(date_value, datetime):
            date_value = date_value.date()
        return date_value.strftime("%Y.%m.%d")
    
    def _format_currency(self, amount: Optional[Union[Decimal, float, int]]) -> str:
        """Format currency in Hungarian format with thousand separators."""
        if amount is None:
            return "0 Ft"
        # Convert to float for formatting
        value = float(amount)
        # Format with thousand separators (space in Hungarian)
        formatted = f"{value:,.0f}".replace(",", " ")
        return f"{formatted} Ft"
    
    def _format_percentage(self, value: Optional[Union[float, Decimal]]) -> str:
        """Format percentage with one decimal place."""
        if value is None:
            return "0,0%"
        return f"{float(value):.1f}%".replace(".", ",")
    
    async def get_contract_utilization_report(
        self,
        contract_ids: Optional[List[UUID]] = None,
        partner_ids: Optional[List[UUID]] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        min_utilization: Optional[float] = None,
        max_utilization: Optional[float] = None,
        include_expired: bool = False,
        include_archived: bool = False,
        page: int = 1,
        page_size: int = 50
    ) -> Dict[str, Any]:
        """
        Get comprehensive contract utilization report.
        
        Args:
            contract_ids: Filter by specific contracts
            partner_ids: Filter by partners
            start_date: Filter contracts starting after this date
            end_date: Filter contracts ending before this date
            min_utilization: Minimum utilization percentage
            max_utilization: Maximum utilization percentage
            include_expired: Include expired contracts
            include_archived: Include archived contracts
            page: Page number for pagination
            page_size: Number of records per page
            
        Returns:
            Dictionary with report data and metadata
        """
        # Build query
        query = select(Contract).options(
            selectinload(Contract.orders),
            selectinload(Contract.partner),
            selectinload(Contract.program)
        )
        
        # Apply filters
        conditions = []
        
        if contract_ids:
            conditions.append(Contract.contract_id.in_(contract_ids))
        
        if partner_ids:
            conditions.append(Contract.partner_id.in_(partner_ids))
        
        if start_date:
            conditions.append(Contract.start_date >= start_date)
        
        if end_date:
            conditions.append(Contract.end_date <= end_date)
        
        if not include_expired:
            conditions.append(Contract.end_date >= date.today())
        
        if not include_archived:
            conditions.append(Contract.is_archived == False)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Get total count for pagination
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total_count = total_result.scalar_one()
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # Execute query
        result = await self.db.execute(query)
        contracts = result.scalars().all()
        
        # Build report data
        report_data = []
        summary_stats = {
            "total_frame_amount": Decimal("0"),
            "total_utilized_amount": Decimal("0"),
            "total_remaining_amount": Decimal("0"),
            "total_orders": 0,
            "completed_orders": 0,
            "pending_orders": 0,
            "average_utilization": 0.0,
            "contracts_above_90_percent": 0,
            "contracts_above_75_percent": 0,
            "expired_contracts": 0,
            "expiring_soon": 0  # Within 30 days
        }
        
        for contract in contracts:
            utilization_percentage = contract.get_utilization_percentage()
            
            # Apply utilization filters
            if min_utilization and utilization_percentage < min_utilization:
                continue
            if max_utilization and utilization_percentage > max_utilization:
                continue
            
            # Count orders by status
            order_stats = self._calculate_order_statistics(contract.orders)
            
            # Determine contract status
            if contract.is_archived:
                status = "archived"
            elif not contract.is_active:
                status = "inactive"
            elif contract.is_expired():
                status = "expired"
                summary_stats["expired_contracts"] += 1
            elif utilization_percentage >= 95:
                status = "nearly_exhausted"
                summary_stats["contracts_above_90_percent"] += 1
            else:
                status = "active"
                if utilization_percentage >= 90:
                    summary_stats["contracts_above_90_percent"] += 1
                elif utilization_percentage >= 75:
                    summary_stats["contracts_above_75_percent"] += 1
            
            # Check if expiring soon
            days_remaining = contract.days_until_expiry()
            if days_remaining is not None and 0 < days_remaining <= 30:
                summary_stats["expiring_soon"] += 1
            
            # Add to report
            report_item = {
                "contract_id": str(contract.contract_id),
                "contract_number": contract.contract_number,
                "title": contract.title,
                "partner_name": contract.partner.company_name if contract.partner else None,
                "frame_amount": float(contract.frame_amount),
                "utilized_amount": float(contract.utilized_amount),
                "remaining_amount": float(contract.remaining_amount),
                "utilization_percentage": utilization_percentage,
                "start_date": self._format_date(contract.start_date),
                "end_date": self._format_date(contract.end_date),
                "days_remaining": days_remaining,
                "status": self._translate(status),
                "order_count": order_stats["total"],
                "completed_orders": order_stats["completed"],
                "pending_orders": order_stats["pending"],
                "cancelled_orders": order_stats["cancelled"]
            }
            report_data.append(report_item)
            
            # Update summary stats
            summary_stats["total_frame_amount"] += contract.frame_amount
            summary_stats["total_utilized_amount"] += contract.utilized_amount
            summary_stats["total_remaining_amount"] += contract.remaining_amount
            summary_stats["total_orders"] += order_stats["total"]
            summary_stats["completed_orders"] += order_stats["completed"]
            summary_stats["pending_orders"] += order_stats["pending"]
        
        # Calculate average utilization
        if report_data:
            total_utilization = sum(item["utilization_percentage"] for item in report_data)
            summary_stats["average_utilization"] = total_utilization / len(report_data)
        
        # Build response
        total_pages = (total_count + page_size - 1) // page_size
        
        return {
            "data": report_data,
            "summary": {
                "total_frame_amount": self._format_currency(summary_stats["total_frame_amount"]),
                "total_utilized_amount": self._format_currency(summary_stats["total_utilized_amount"]),
                "total_remaining_amount": self._format_currency(summary_stats["total_remaining_amount"]),
                "average_utilization": self._format_percentage(summary_stats["average_utilization"]),
                "total_orders": summary_stats["total_orders"],
                "completed_orders": summary_stats["completed_orders"],
                "pending_orders": summary_stats["pending_orders"],
                "contracts_above_90_percent": summary_stats["contracts_above_90_percent"],
                "contracts_above_75_percent": summary_stats["contracts_above_75_percent"],
                "expired_contracts": summary_stats["expired_contracts"],
                "expiring_soon": summary_stats["expiring_soon"]
            },
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "total_count": total_count,
                "has_next": page < total_pages,
                "has_previous": page > 1
            },
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "contract_utilization",
                "filters_applied": {
                    "contract_ids": contract_ids is not None,
                    "partner_ids": partner_ids is not None,
                    "date_range": start_date is not None or end_date is not None,
                    "utilization_range": min_utilization is not None or max_utilization is not None
                }
            }
        }
    
    def _calculate_order_statistics(self, orders: List[Order]) -> Dict[str, int]:
        """Calculate order statistics from a list of orders."""
        stats = {
            "total": len(orders),
            "completed": 0,
            "pending": 0,
            "cancelled": 0,
            "draft": 0,
            "sent": 0,
            "in_progress": 0,
            "paid": 0,
            "closed": 0
        }
        
        for order in orders:
            if order.status == OrderStatus.COMPLETED:
                stats["completed"] += 1
            elif order.status == OrderStatus.CANCELLED:
                stats["cancelled"] += 1
            elif order.status == OrderStatus.DRAFT:
                stats["draft"] += 1
                stats["pending"] += 1
            elif order.status == OrderStatus.SENT:
                stats["sent"] += 1
                stats["pending"] += 1
            elif order.status == OrderStatus.IN_PROGRESS:
                stats["in_progress"] += 1
                stats["pending"] += 1
            elif order.status == OrderStatus.PAID:
                stats["paid"] += 1
                stats["completed"] += 1
            elif order.status == OrderStatus.CLOSED:
                stats["closed"] += 1
                stats["completed"] += 1
        
        return stats
    
    async def get_order_status_distribution(
        self,
        partner_id: Optional[UUID] = None,
        contract_id: Optional[UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Get order status distribution analytics.
        
        Args:
            partner_id: Filter by partner
            contract_id: Filter by contract
            start_date: Filter orders after this date
            end_date: Filter orders before this date
            
        Returns:
            Order status distribution data
        """
        # Build query for order counts by status
        query = select(
            Order.status,
            func.count(Order.order_id).label("count"),
            func.sum(Order.order_amount).label("total_amount"),
            func.avg(Order.order_amount).label("avg_amount")
        ).group_by(Order.status)
        
        # Apply filters
        conditions = []
        if partner_id:
            conditions.append(Order.partner_id == partner_id)
        if contract_id:
            conditions.append(Order.contract_id == contract_id)
        if start_date:
            conditions.append(Order.order_date >= start_date)
        if end_date:
            conditions.append(Order.order_date <= end_date)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Execute query
        result = await self.db.execute(query)
        status_data = result.all()
        
        # Build distribution data
        distribution = {}
        total_count = 0
        total_amount = Decimal("0")
        
        for row in status_data:
            status_key = row.status.value if row.status else "unknown"
            distribution[status_key] = {
                "status": status_key,  # Add status field for schema
                "count": row.count,
                "percentage": 0.0,  # Will calculate after
                "total_amount": float(row.total_amount) if row.total_amount else 0.0,
                "average_amount": float(row.avg_amount) if row.avg_amount else 0.0,
                "label": self._translate(status_key)
            }
            total_count += row.count
            total_amount += row.total_amount if row.total_amount else Decimal("0")
        
        # Calculate percentages
        if total_count > 0:
            for status in distribution.values():
                status["percentage"] = (status["count"] / total_count) * 100
        
        # Add summary statistics
        # Need to duplicate distribution data with status field for status_breakdown
        status_breakdown = {}
        for status_key, data in distribution.items():
            status_breakdown[status_key] = {
                "status": status_key,
                "count": data["count"],
                "percentage": data["percentage"],
                "total_amount": data["total_amount"],
                "average_amount": data["average_amount"],
                "label": data["label"]
            }
        
        summary = {
            "total_orders": total_count,
            "total_amount": self._format_currency(total_amount),
            "status_breakdown": status_breakdown,
            "completion_rate": self._calculate_completion_rate(distribution),
            "cancellation_rate": self._calculate_cancellation_rate(distribution)
        }
        
        return {
            "distribution": distribution,
            "summary": summary,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "order_status",  # Add report_type for schema
                "filters": {
                    "partner_id": str(partner_id) if partner_id else None,
                    "contract_id": str(contract_id) if contract_id else None,
                    "date_range": {
                        "start": self._format_date(start_date),
                        "end": self._format_date(end_date)
                    }
                }
            }
        }
    
    def _calculate_completion_rate(self, distribution: Dict[str, Any]) -> float:
        """Calculate order completion rate."""
        completed_statuses = ["completed", "paid", "closed"]
        completed_count = sum(
            distribution.get(status, {}).get("count", 0)
            for status in completed_statuses
        )
        total_count = sum(
            status_data.get("count", 0)
            for status_data in distribution.values()
        )
        
        if total_count == 0:
            return 0.0
        return (completed_count / total_count) * 100
    
    def _calculate_cancellation_rate(self, distribution: Dict[str, Any]) -> float:
        """Calculate order cancellation rate."""
        cancelled_count = distribution.get("cancelled", {}).get("count", 0)
        total_count = sum(
            status_data.get("count", 0)
            for status_data in distribution.values()
        )
        
        if total_count == 0:
            return 0.0
        return (cancelled_count / total_count) * 100
    
    async def get_partner_performance_metrics(
        self,
        partner_ids: Optional[List[UUID]] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        page: int = 1,
        page_size: int = 25
    ) -> Dict[str, Any]:
        """
        Get partner performance metrics.
        
        Args:
            partner_ids: Filter by specific partners
            start_date: Start of reporting period
            end_date: End of reporting period
            page: Page number for pagination
            page_size: Number of records per page
            
        Returns:
            Partner performance data
        """
        # Build base query for partners with related data
        query = select(Partner).options(
            selectinload(Partner.contracts),
            selectinload(Partner.orders),
            selectinload(Partner.guest_users)
        )
        
        # Apply partner filter
        if partner_ids:
            query = query.where(Partner.partner_id.in_(partner_ids))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total_count = total_result.scalar_one()
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size).order_by(Partner.company_name)
        
        # Execute query
        result = await self.db.execute(query)
        partners = result.scalars().all()
        
        # Build performance data
        performance_data = []
        
        for partner in partners:
            # Filter contracts and orders by date range
            contracts = partner.contracts
            orders = partner.orders
            
            if start_date:
                contracts = [c for c in contracts if c.start_date >= start_date]
                orders = [o for o in orders if o.order_date >= start_date]
            
            if end_date:
                contracts = [c for c in contracts if c.end_date <= end_date]
                orders = [o for o in orders if o.order_date <= end_date]
            
            # Calculate metrics
            active_contracts = len([c for c in contracts if c.is_active and not c.is_expired()])
            total_contract_value = sum(c.frame_amount for c in contracts)
            total_utilized = sum(c.utilized_amount for c in contracts)
            
            order_stats = self._calculate_order_statistics(orders)
            completion_rate = 0.0
            if order_stats["total"] > 0:
                completion_rate = (order_stats["completed"] / order_stats["total"]) * 100
            
            # Calculate average delay
            delays = []
            for order in orders:
                if order.has_delay and order.delay_days:
                    delays.append(order.delay_days)
            avg_delay = sum(delays) / len(delays) if delays else 0
            
            performance_item = {
                "partner_id": str(partner.partner_id),
                "partner_code": partner.partner_code,
                "company_name": partner.company_name,
                "tax_number": partner.tax_number,
                "active_contracts": active_contracts,
                "total_contracts": len(contracts),
                "total_contract_value": float(total_contract_value),
                "total_utilized": float(total_utilized),
                "utilization_rate": float((total_utilized / total_contract_value * 100)) if total_contract_value > 0 else 0,
                "total_orders": order_stats["total"],
                "completed_orders": order_stats["completed"],
                "pending_orders": order_stats["pending"],
                "cancelled_orders": order_stats["cancelled"],
                "completion_rate": completion_rate,
                "average_delay_days": avg_delay,
                "guest_users_count": len(partner.guest_users),
                "is_active": partner.is_active,
                "is_verified": partner.is_verified
            }
            performance_data.append(performance_item)
        
        # Sort by total contract value (descending)
        performance_data.sort(key=lambda x: x["total_contract_value"], reverse=True)
        
        # Calculate summary statistics
        if performance_data:
            summary = {
                "total_partners": len(performance_data),
                "active_partners": len([p for p in performance_data if p["is_active"]]),
                "verified_partners": len([p for p in performance_data if p["is_verified"]]),
                "total_contract_value": sum(p["total_contract_value"] for p in performance_data),
                "total_utilized": sum(p["total_utilized"] for p in performance_data),
                "average_completion_rate": sum(p["completion_rate"] for p in performance_data) / len(performance_data),
                "total_orders": sum(p["total_orders"] for p in performance_data),
                "total_completed_orders": sum(p["completed_orders"] for p in performance_data)
            }
        else:
            summary = {
                "total_partners": 0,
                "active_partners": 0,
                "verified_partners": 0,
                "total_contract_value": 0,
                "total_utilized": 0,
                "average_completion_rate": 0,
                "total_orders": 0,
                "total_completed_orders": 0
            }
        
        # Build response
        total_pages = (total_count + page_size - 1) // page_size
        
        return {
            "data": performance_data,
            "summary": summary,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "total_count": total_count,
                "has_next": page < total_pages,
                "has_previous": page > 1
            },
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "partner_performance",
                "period": {
                    "start": self._format_date(start_date),
                    "end": self._format_date(end_date)
                }
            }
        }
    
    async def get_dashboard_aggregations(
        self,
        time_period: str = "this_month"
    ) -> Dict[str, Any]:
        """
        Get aggregated data for dashboard display with caching.
        
        Args:
            time_period: Time period for aggregation
            
        Returns:
            Dashboard aggregation data
        """
        # Try to get from cache
        cache_key = f"dashboard_aggregations_{time_period}"
        cached_data = await self.cache.get(cache_key)
        if cached_data:
            return cached_data
        
        # Calculate date range
        start_date, end_date = self._get_date_range(time_period)
        
        # Get contract statistics
        contract_stats = await self._get_contract_statistics(start_date, end_date)
        
        # Get order statistics
        order_stats = await self._get_order_statistics(start_date, end_date)
        
        # Get partner statistics
        partner_stats = await self._get_partner_statistics()
        
        # Get recent activities
        recent_activities = await self._get_recent_activities(10)
        
        # Get alerts
        alerts = await self._get_system_alerts()
        
        # Build dashboard data
        dashboard_data = {
            "contracts": contract_stats,
            "orders": order_stats,
            "partners": partner_stats,
            "recent_activities": recent_activities,
            "alerts": alerts,
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "dashboard",
                "time_period": time_period,
                "date_range": {
                    "start": self._format_date(start_date),
                    "end": self._format_date(end_date)
                }
            }
        }
        
        # Cache for 5 minutes
        await self.cache.set(cache_key, dashboard_data, ttl=300)
        
        return dashboard_data
    
    def _get_date_range(self, time_period: str) -> Tuple[date, date]:
        """Get date range for a time period."""
        today = date.today()
        
        if time_period == "today":
            return today, today
        elif time_period == "this_week":
            start = today - timedelta(days=today.weekday())
            return start, today
        elif time_period == "this_month":
            start = date(today.year, today.month, 1)
            return start, today
        elif time_period == "this_quarter":
            quarter = (today.month - 1) // 3
            start_month = quarter * 3 + 1
            start = date(today.year, start_month, 1)
            return start, today
        elif time_period == "this_year":
            start = date(today.year, 1, 1)
            return start, today
        elif time_period == "last_30_days":
            start = today - timedelta(days=30)
            return start, today
        elif time_period == "last_90_days":
            start = today - timedelta(days=90)
            return start, today
        else:
            # Default to this month
            start = date(today.year, today.month, 1)
            return start, today
    
    async def _get_contract_statistics(
        self,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """Get contract statistics for dashboard."""
        # Total and active contracts
        total_result = await self.db.execute(
            select(func.count(Contract.contract_id))
        )
        total_contracts = total_result.scalar_one()
        
        active_result = await self.db.execute(
            select(func.count(Contract.contract_id))
            .where(
                and_(
                    Contract.is_active == True,
                    Contract.is_archived == False,
                    Contract.end_date >= date.today()
                )
            )
        )
        active_contracts = active_result.scalar_one()
        
        # New contracts in period
        new_result = await self.db.execute(
            select(func.count(Contract.contract_id))
            .where(
                and_(
                    Contract.created_at >= datetime.combine(start_date, datetime.min.time()),
                    Contract.created_at <= datetime.combine(end_date, datetime.max.time())
                )
            )
        )
        new_contracts = new_result.scalar_one()
        
        # Financial statistics
        financial_result = await self.db.execute(
            select(
                func.sum(Contract.frame_amount),
                func.sum(Contract.utilized_amount),
                func.sum(Contract.remaining_amount)
            ).where(Contract.is_active == True)
        )
        frame_sum, utilized_sum, remaining_sum = financial_result.one()
        
        # Average utilization
        avg_utilization = 0.0
        if frame_sum and frame_sum > 0:
            avg_utilization = float((utilized_sum or 0) / frame_sum * 100)
        
        return {
            "total": total_contracts,
            "active": active_contracts,
            "new_this_period": new_contracts,
            "total_frame_amount": float(frame_sum or 0),
            "total_utilized": float(utilized_sum or 0),
            "total_remaining": float(remaining_sum or 0),
            "average_utilization": avg_utilization,
            "expiring_soon": await self._count_expiring_contracts(30)
        }
    
    async def _get_order_statistics(
        self,
        start_date: date,
        end_date: date
    ) -> Dict[str, Any]:
        """Get order statistics for dashboard."""
        # Total orders
        total_result = await self.db.execute(
            select(func.count(Order.order_id))
        )
        total_orders = total_result.scalar_one()
        
        # New orders in period
        new_result = await self.db.execute(
            select(func.count(Order.order_id))
            .where(
                and_(
                    Order.order_date >= start_date,
                    Order.order_date <= end_date
                )
            )
        )
        new_orders = new_result.scalar_one()
        
        # Orders by status
        status_result = await self.db.execute(
            select(
                Order.status,
                func.count(Order.order_id)
            ).group_by(Order.status)
        )
        status_counts = {row[0].value: row[1] for row in status_result}
        
        # Financial statistics
        financial_result = await self.db.execute(
            select(
                func.sum(Order.order_amount),
                func.sum(Order.paid_amount),
                func.sum(Order.penalty_amount)
            ).where(
                and_(
                    Order.order_date >= start_date,
                    Order.order_date <= end_date
                )
            )
        )
        order_sum, paid_sum, penalty_sum = financial_result.one()
        
        # Overdue orders
        overdue_result = await self.db.execute(
            select(func.count(Order.order_id))
            .where(
                and_(
                    Order.deadline < date.today(),
                    Order.status.in_([
                        OrderStatus.IN_PROGRESS,
                        OrderStatus.SENT
                    ])
                )
            )
        )
        overdue_orders = overdue_result.scalar_one()
        
        return {
            "total": total_orders,
            "new_this_period": new_orders,
            "status_distribution": status_counts,
            "total_amount": float(order_sum or 0),
            "paid_amount": float(paid_sum or 0),
            "penalty_amount": float(penalty_sum or 0),
            "overdue": overdue_orders,
            "completion_rate": self._calculate_order_completion_rate(status_counts)
        }
    
    def _calculate_order_completion_rate(self, status_counts: Dict[str, int]) -> float:
        """Calculate order completion rate from status counts."""
        completed = status_counts.get("completed", 0) + status_counts.get("paid", 0) + status_counts.get("closed", 0)
        total = sum(status_counts.values())
        
        if total == 0:
            return 0.0
        return (completed / total) * 100
    
    async def _get_partner_statistics(self) -> Dict[str, Any]:
        """Get partner statistics for dashboard."""
        # Total and active partners
        total_result = await self.db.execute(
            select(func.count(Partner.partner_id))
        )
        total_partners = total_result.scalar_one()
        
        active_result = await self.db.execute(
            select(func.count(Partner.partner_id))
            .where(Partner.is_active == True)
        )
        active_partners = active_result.scalar_one()
        
        # Verified partners
        verified_result = await self.db.execute(
            select(func.count(Partner.partner_id))
            .where(Partner.is_verified == True)
        )
        verified_partners = verified_result.scalar_one()
        
        # Guest users
        guest_result = await self.db.execute(
            select(func.count(GuestUser.guest_user_id))
        )
        total_guests = guest_result.scalar_one()
        
        return {
            "total": total_partners,
            "active": active_partners,
            "verified": verified_partners,
            "total_guest_users": total_guests
        }
    
    async def _count_expiring_contracts(self, days: int) -> int:
        """Count contracts expiring within specified days."""
        future_date = date.today() + timedelta(days=days)
        
        result = await self.db.execute(
            select(func.count(Contract.contract_id))
            .where(
                and_(
                    Contract.end_date >= date.today(),
                    Contract.end_date <= future_date,
                    Contract.is_active == True
                )
            )
        )
        return result.scalar_one()
    
    async def _get_recent_activities(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent system activities."""
        # Get recent audit logs
        result = await self.db.execute(
            select(AuditLog)
            .order_by(AuditLog.timestamp.desc())
            .limit(limit)
        )
        logs = result.scalars().all()
        
        activities = []
        for log in logs:
            activities.append({
                "timestamp": log.timestamp.isoformat(),
                "action": log.action,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "user": log.user_id,
                "description": log.entity_name
            })
        
        return activities
    
    async def _get_system_alerts(self) -> List[Dict[str, Any]]:
        """Get system alerts for dashboard."""
        alerts = []
        
        # Check for contracts expiring soon
        expiring_count = await self._count_expiring_contracts(7)
        if expiring_count > 0:
            alerts.append({
                "type": "warning",
                "message": f"{expiring_count} szerződés lejár 7 napon belül",
                "priority": "high"
            })
        
        # Check for high utilization contracts
        high_util_result = await self.db.execute(
            select(func.count(Contract.contract_id))
            .where(
                and_(
                    Contract.is_active == True,
                    (Contract.utilized_amount / Contract.frame_amount) >= 0.9
                )
            )
        )
        high_util_count = high_util_result.scalar_one()
        
        if high_util_count > 0:
            alerts.append({
                "type": "info",
                "message": f"{high_util_count} szerződés 90% feletti kihasználtsággal",
                "priority": "medium"
            })
        
        # Check for overdue orders
        overdue_result = await self.db.execute(
            select(func.count(Order.order_id))
            .where(
                and_(
                    Order.deadline < date.today(),
                    Order.status == OrderStatus.IN_PROGRESS
                )
            )
        )
        overdue_count = overdue_result.scalar_one()
        
        if overdue_count > 0:
            alerts.append({
                "type": "error",
                "message": f"{overdue_count} határidőn túli megrendelés",
                "priority": "high"
            })
        
        return alerts
    
    async def generate_excel_report(
        self,
        report_type: str,
        data: Dict[str, Any],
        include_charts: bool = True
    ) -> bytes:
        """
        Generate Excel report with Hungarian formatting.
        
        Args:
            report_type: Type of report to generate
            data: Report data
            include_charts: Whether to include charts
            
        Returns:
            Excel file as bytes
        """
        # Create workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        
        # Set title based on report type
        if report_type == "contract_utilization":
            ws.title = "Szerződés kihasználtság"
            self._create_utilization_worksheet(ws, data, include_charts)
        elif report_type == "order_status":
            ws.title = "Megrendelés státusz"
            self._create_order_status_worksheet(ws, data, include_charts)
        elif report_type == "partner_performance":
            ws.title = "Partner teljesítmény"
            self._create_partner_worksheet(ws, data, include_charts)
        else:
            ws.title = "Jelentés"
            self._create_generic_worksheet(ws, data)
        
        # Add summary sheet if data contains summary
        if "summary" in data:
            summary_ws = wb.create_sheet("Összesítő")
            self._create_summary_worksheet(summary_ws, data["summary"])
        
        # Add metadata sheet
        meta_ws = wb.create_sheet("Információ")
        self._create_metadata_worksheet(meta_ws, data.get("metadata", {}))
        
        # Save to bytes
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        
        return output.getvalue()
    
    def _create_utilization_worksheet(
        self,
        ws,
        data: Dict[str, Any],
        include_charts: bool
    ):
        """Create contract utilization worksheet."""
        # Define styles
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        # Add headers
        headers = [
            "Szerződésszám",
            "Megnevezés",
            "Partner",
            "Keretösszeg (HUF)",
            "Felhasznált (HUF)",
            "Fennmaradó (HUF)",
            "Kihasználtság (%)",
            "Kezdés",
            "Lejárat",
            "Hátralévő napok",
            "Státusz",
            "Megrendelések"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
        
        # Add data
        for row_idx, item in enumerate(data.get("data", []), 2):
            ws.cell(row=row_idx, column=1, value=item.get("contract_number"))
            ws.cell(row=row_idx, column=2, value=item.get("title"))
            ws.cell(row=row_idx, column=3, value=item.get("partner_name"))
            ws.cell(row=row_idx, column=4, value=item.get("frame_amount"))
            ws.cell(row=row_idx, column=5, value=item.get("utilized_amount"))
            ws.cell(row=row_idx, column=6, value=item.get("remaining_amount"))
            ws.cell(row=row_idx, column=7, value=item.get("utilization_percentage"))
            ws.cell(row=row_idx, column=8, value=item.get("start_date"))
            ws.cell(row=row_idx, column=9, value=item.get("end_date"))
            ws.cell(row=row_idx, column=10, value=item.get("days_remaining", "-"))
            ws.cell(row=row_idx, column=11, value=item.get("status"))
            ws.cell(row=row_idx, column=12, value=item.get("order_count"))
            
            # Format currency cells
            for col in [4, 5, 6]:
                cell = ws.cell(row=row_idx, column=col)
                cell.number_format = '#,##0 "Ft"'
            
            # Format percentage
            ws.cell(row=row_idx, column=7).number_format = '0.0%'
        
        # Auto-adjust column widths
        for column_cells in ws.columns:
            length = max(len(str(cell.value or "")) for cell in column_cells)
            ws.column_dimensions[column_cells[0].column_letter].width = min(length + 2, 50)
        
        # Add chart if requested
        if include_charts and len(data.get("data", [])) > 0:
            # Create pie chart for status distribution
            pie = PieChart()
            pie.title = "Státusz megoszlás"
            
            # Count statuses
            status_counts = defaultdict(int)
            for item in data.get("data", []):
                status_counts[item.get("status", "Ismeretlen")] += 1
            
            # Add data to worksheet for chart
            chart_start_row = len(data.get("data", [])) + 4
            ws.cell(row=chart_start_row, column=1, value="Státusz")
            ws.cell(row=chart_start_row, column=2, value="Darab")
            
            for idx, (status, count) in enumerate(status_counts.items(), 1):
                ws.cell(row=chart_start_row + idx, column=1, value=status)
                ws.cell(row=chart_start_row + idx, column=2, value=count)
            
            # Set chart data
            data_ref = Reference(ws, min_col=2, min_row=chart_start_row, max_row=chart_start_row + len(status_counts))
            categories = Reference(ws, min_col=1, min_row=chart_start_row + 1, max_row=chart_start_row + len(status_counts))
            pie.add_data(data_ref, titles_from_data=True)
            pie.set_categories(categories)
            
            # Position chart
            ws.add_chart(pie, f"N{chart_start_row}")
    
    def _create_order_status_worksheet(
        self,
        ws,
        data: Dict[str, Any],
        include_charts: bool
    ):
        """Create order status worksheet."""
        # Add distribution data
        distribution = data.get("distribution", {})
        
        # Headers
        headers = ["Státusz", "Darabszám", "Százalék (%)", "Összérték (HUF)", "Átlag érték (HUF)"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
        
        # Data
        row_idx = 2
        for status_key, status_data in distribution.items():
            ws.cell(row=row_idx, column=1, value=status_data.get("label", status_key))
            ws.cell(row=row_idx, column=2, value=status_data.get("count", 0))
            ws.cell(row=row_idx, column=3, value=status_data.get("percentage", 0))
            ws.cell(row=row_idx, column=4, value=status_data.get("total_amount", 0))
            ws.cell(row=row_idx, column=5, value=status_data.get("average_amount", 0))
            
            # Format cells
            ws.cell(row=row_idx, column=3).number_format = '0.0%'
            ws.cell(row=row_idx, column=4).number_format = '#,##0 "Ft"'
            ws.cell(row=row_idx, column=5).number_format = '#,##0 "Ft"'
            
            row_idx += 1
        
        # Auto-adjust columns
        for column_cells in ws.columns:
            length = max(len(str(cell.value or "")) for cell in column_cells)
            ws.column_dimensions[column_cells[0].column_letter].width = min(length + 2, 50)
    
    def _create_partner_worksheet(
        self,
        ws,
        data: Dict[str, Any],
        include_charts: bool
    ):
        """Create partner performance worksheet."""
        # Headers
        headers = [
            "Partner kód",
            "Cégnév",
            "Adószám",
            "Aktív szerződések",
            "Összes szerződés érték",
            "Kihasználtság (%)",
            "Megrendelések",
            "Teljesítési arány (%)",
            "Átlag késés (nap)"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
        
        # Data
        for row_idx, item in enumerate(data.get("data", []), 2):
            ws.cell(row=row_idx, column=1, value=item.get("partner_code"))
            ws.cell(row=row_idx, column=2, value=item.get("company_name"))
            ws.cell(row=row_idx, column=3, value=item.get("tax_number"))
            ws.cell(row=row_idx, column=4, value=item.get("active_contracts"))
            ws.cell(row=row_idx, column=5, value=item.get("total_contract_value"))
            ws.cell(row=row_idx, column=6, value=item.get("utilization_rate"))
            ws.cell(row=row_idx, column=7, value=item.get("total_orders"))
            ws.cell(row=row_idx, column=8, value=item.get("completion_rate"))
            ws.cell(row=row_idx, column=9, value=item.get("average_delay_days"))
            
            # Format cells
            ws.cell(row=row_idx, column=5).number_format = '#,##0 "Ft"'
            ws.cell(row=row_idx, column=6).number_format = '0.0%'
            ws.cell(row=row_idx, column=8).number_format = '0.0%'
    
    def _create_generic_worksheet(self, ws, data: Dict[str, Any]):
        """Create generic worksheet for any data."""
        if "data" in data and isinstance(data["data"], list) and data["data"]:
            # Get headers from first item
            first_item = data["data"][0]
            headers = list(first_item.keys())
            
            # Write headers
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
            
            # Write data
            for row_idx, item in enumerate(data["data"], 2):
                for col, header in enumerate(headers, 1):
                    ws.cell(row=row_idx, column=col, value=item.get(header))
    
    def _create_summary_worksheet(self, ws, summary: Dict[str, Any]):
        """Create summary worksheet."""
        ws.title = "Összesítő"
        
        row_idx = 1
        for key, value in summary.items():
            # Translate key
            label = self._translate(key)
            ws.cell(row=row_idx, column=1, value=label)
            ws.cell(row=row_idx, column=2, value=value)
            
            # Make label bold
            ws.cell(row=row_idx, column=1).font = Font(bold=True)
            
            row_idx += 1
        
        # Auto-adjust columns
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
    
    def _create_metadata_worksheet(self, ws, metadata: Dict[str, Any]):
        """Create metadata worksheet."""
        ws.title = "Információ"
        
        # Add metadata
        ws.cell(row=1, column=1, value="Jelentés információk")
        ws.cell(row=1, column=1).font = Font(bold=True, size=14)
        
        ws.cell(row=3, column=1, value="Létrehozva:")
        ws.cell(row=3, column=2, value=metadata.get("generated_at", datetime.now().isoformat()))
        
        ws.cell(row=4, column=1, value="Jelentés típusa:")
        ws.cell(row=4, column=2, value=self._translate(metadata.get("report_type", "general")))
        
        if "period" in metadata:
            ws.cell(row=5, column=1, value="Időszak:")
            period = metadata["period"]
            ws.cell(row=5, column=2, value=f"{period.get('start', '-')} - {period.get('end', '-')}")
        
        if "filters_applied" in metadata:
            ws.cell(row=7, column=1, value="Alkalmazott szűrők:")
            ws.cell(row=7, column=1).font = Font(bold=True)
            
            row_idx = 8
            for filter_name, is_applied in metadata["filters_applied"].items():
                if is_applied:
                    ws.cell(row=row_idx, column=1, value=f"  • {filter_name}")
                    row_idx += 1
        
        # Auto-adjust columns
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 40