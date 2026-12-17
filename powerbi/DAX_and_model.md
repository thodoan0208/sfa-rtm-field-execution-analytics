# Power BI build blueprint (not a deployed dashboard)

Import outlets, visits, sfa_orders, order_lines, target_upload_template and reconciliation_exceptions. Data types: dates Date, counts Whole Number, amount VND Whole Number. Use outlets[outlet_id] 1:* visits[outlet_id]; outlets[outlet_id] 1:* sfa_orders[outlet_id]; sfa_orders[order_id] 1:* order_lines[order_id]. Single direction from dimensions to facts. Do not additionally connect visits to sfa_orders (ambiguous filter path). Add Date dimension to both visits and orders (one-to-many) and use Date slicers. For route target analysis, use a distinct Route dimension filtering outlets and target; do not join target directly to visits.

Measures (create individually):
```DAX
Planned Visits = SUM(visits[planned])
Completed Visits = SUM(visits[completed])
Productive Calls = SUM(visits[order_captured])
Visit Compliance % = DIVIDE([Completed Visits], [Planned Visits])
Strike Rate % = DIVIDE([Productive Calls], [Completed Visits])
Productive Call Ratio % = DIVIDE([Productive Calls], [Planned Visits])
Order Capture = DISTINCTCOUNT(sfa_orders[order_id])
Active Outlets = DISTINCTCOUNT(sfa_orders[outlet_id])
Eligible Outlets = CALCULATE(DISTINCTCOUNT(outlets[outlet_id]), outlets[active] = 1)
Captured Value VND = SUM(sfa_orders[amount_vnd])
Order Exceptions = DISTINCTCOUNT(reconciliation_exceptions[order_id])
```
Format % as percentage. The exceptions table is standalone; display its status breakdown separately or enrich with mapped order region before slicing by region. For SKU ND use an order-line/outlet joined view or enable a scoped DAX calculation, not a bidirectional relationship by default. The SQL ND output is an overall-period baseline only.

Dashboard pages:
1. Executive daily: cards for planned visits, completed, compliance, strike, order count; date/region slicers; trends by date; route matrix highlighting gaps.
2. Field execution: route/SR drilldown, outlet list and missed planned calls, target vs captured orders.
3. Data quality: exceptions by status, order ID and SFA/DMS/SAP amount; ticket owner and closure progress.
4. Adoption: placeholder design awaiting login/provisioned-user logs. Active users, adoption %, sync issues, last activity.

Expected overall KPI values: 1,680 planned, 1,523 completed, 1,099 productive, 90.65% compliance, 72.16% strike. Verify figures after import.
