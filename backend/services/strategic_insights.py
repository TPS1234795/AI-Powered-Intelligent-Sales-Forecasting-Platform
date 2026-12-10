
from services.sales_analytics import get_sales_analytics


def generate_strategic_insights():
    """Generate business insights from sales analytics."""

    analytics = get_sales_analytics()

    categories = analytics["category_performance"]
    regions = analytics["region_performance"]
    subcategories = analytics["subcategory_performance"]
    products = analytics["top_10_products"]

    insights = []

    # 1. Best-performing category
    best_category = max(
        categories,
        key=lambda x: x["total_sales"]
    )

    insights.append({
        "type": "strength",
        "title": "Top Sales Category",
        "message": (
            f"{best_category['product_category']} is the "
            f"highest-selling category with sales of "
            f"{best_category['total_sales']:.2f}."
        ),
        "recommendation": (
            "Maintain product availability and focus on "
            "customer retention in this category."
        )
    })

    # 2. Best-performing region
    best_region = max(
        regions,
        key=lambda x: x["total_sales"]
    )

    insights.append({
        "type": "opportunity",
        "title": "Strongest Sales Region",
        "message": (
            f"{best_region['region']} is the leading region "
            f"with sales of {best_region['total_sales']:.2f}."
        ),
        "recommendation": (
            "Study successful sales strategies in this region "
            "and apply them to weaker regions."
        )
    })

    # 3. Loss-making subcategories
    loss_categories = [
        item for item in subcategories
        if item["total_profit"] < 0
    ]

    for item in loss_categories:
        insights.append({
            "type": "warning",
            "title": "Loss-Making Product Subcategory",
            "message": (
                f"{item['product_sub-category']} generated a "
                f"loss of {abs(item['total_profit']):.2f}."
            ),
            "recommendation": (
                "Review product costs, discounts, pricing "
                "and shipping expenses."
            )
        })

    # 4. High-sales but loss-making products
    loss_products = [
        item for item in products
        if item["total_profit"] < 0
    ]

    for item in loss_products:
        insights.append({
            "type": "warning",
            "title": "High-Sales Loss-Making Product",
            "message": (
                f"{item['product_name']} has sales of "
                f"{item['total_sales']:.2f} but profit of "
                f"{item['total_profit']:.2f}."
            ),
            "recommendation": (
                "Review pricing and operating costs before "
                "increasing sales of this product."
            )
        })

    # 5. Overall business performance
    total_sales = analytics["total_sales"]
    total_profit = analytics["total_profit"]

    profit_margin = (
        (total_profit / total_sales) * 100
        if total_sales else 0
    )

    insights.append({
        "type": "performance",
        "title": "Overall Profit Margin",
        "message": (
            f"The overall profit margin is "
            f"{profit_margin:.2f}%."
        ),
        "recommendation": (
            "Monitor profit margins regularly and prioritize "
            "profitable products."
        )
    })

    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "profit_margin_percentage": round(profit_margin, 2),
        "total_insights": len(insights),
        "strategic_insights": insights
    }
