"""Spark Pay Python package — CLRTY-1 payment links + usage metering."""

from .clarity_payment_funnel import ClarityPaymentFunnel, resolve_pool, load_pool_registry
from .spark_usage import SparkUsageBillingEngine
from .cross_route import build_cross_route_index, verify_all_routes

__all__ = [
    "ClarityPaymentFunnel",
    "SparkUsageBillingEngine",
    "resolve_pool",
    "load_pool_registry",
    "build_cross_route_index",
    "verify_all_routes",
]
__version__ = "1.0.0"
