from tools.analytics import (
    analyze_revenue,
    compare_months,
    get_sales_summary
)

print("\n=== SENKU SALES SUMMARY ===")
print(get_sales_summary())

print("\n=== REVENUE BY PRODUCT ===")
print(analyze_revenue("product"))

print("\n=== REVENUE BY REGION ===")
print(analyze_revenue("region"))

print("\n=== SEPTEMBER VS OCTOBER 2026 ===")
print(compare_months("2026-09", "2026-10"))