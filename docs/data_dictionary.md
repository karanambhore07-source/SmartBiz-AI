
# SmartBiz AI - Data Dictionary

## Project Information
- Project Name: SmartBiz AI
- Domain: Retail / E-commerce
- Dataset: UCI Online Retail II
- Data Source: UCI Machine Learning Repository

## Dataset Columns

| Column Name | Description | Data Type | Business Usage |
|---|---|---|---|
| Invoice | Invoice or transaction number | String | Identify transactions |
| StockCode | Product identification code | String | Identify products |
| Description | Product name or description | String | Product analysis |
| Quantity | Number of items purchased | Integer | Sales and returns analysis |
| InvoiceDate | Date and time of transaction | DateTime | Time-based analysis |
| Price | Price per unit | Float | Revenue calculation |
| Customer ID | Customer identification number | Float | Customer analysis |
| Country | Customer country | String | Geographic analysis |

## Business Questions

1. Which products generate the highest sales?
2. Which countries have the highest sales?
3. Which months have the highest sales?
4. Who are the most valuable customers?
5. How many transactions are cancelled?
6. What is the return transaction pattern?

## Important Dataset Limitations

- Product cost is not available.
- Actual profit cannot be calculated.
- Inventory stock information is not available.
- Product quality information is not available.
- Missing Customer IDs may affect customer-level analysis.

## Revenue Calculation

Revenue = Quantity * Price

Note:
Revenue is a transaction value estimate. Negative quantities may represent returns.
