def generate_business_insights(data):
    """
    Generate business insights using sales performance data.
    """

    insights = []

    total_revenue = float(data.get("total_revenue") or 0)
    total_customers = int(data.get("total_customers") or 0)
    total_transactions = int(data.get("total_transactions") or 0)

    # Revenue Insight
    if total_revenue > 0:
        insights.append(
            f"Your business has generated total revenue of Rs. {total_revenue:,.2f}."
        )
    else:
        insights.append(
            "No revenue data is currently available."
        )

    # Customer Insight
    if total_customers > 0:
        insights.append(
            f"You have served {total_customers:,} unique customers."
        )

    # Transaction Insight
    if total_transactions > 0:
        average_order_value = total_revenue / total_transactions

        insights.append(
            f"Your average order value is Rs. {average_order_value:,.2f}."
        )

    # Business Recommendation
    if total_revenue > 0 and total_transactions > 0:
        insights.append(
            "Recommendation: Analyze your top-selling products "
            "and focus on strategies that increase repeat purchases."
        )

    return insights