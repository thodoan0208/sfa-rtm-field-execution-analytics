DROP VIEW IF EXISTS route_kpis;
CREATE VIEW route_kpis AS
SELECT o.region,o.distributor,o.route,o.sr,COUNT(*) planned_visits,SUM(v.completed) completed_visits,
SUM(v.order_captured) productive_calls,
ROUND(100.0*SUM(v.completed)/NULLIF(COUNT(*),0),2) visit_compliance_pct,
ROUND(100.0*SUM(v.order_captured)/NULLIF(SUM(v.completed),0),2) strike_rate_pct,
ROUND(100.0*SUM(v.order_captured)/NULLIF(COUNT(*),0),2) call_productivity_pct,
COUNT(DISTINCT CASE WHEN v.order_captured=1 THEN v.outlet_id END) active_outlets,
COUNT(DISTINCT v.outlet_id) assigned_outlets
FROM visits v JOIN outlets o ON v.outlet_id=o.outlet_id GROUP BY 1,2,3,4;
DROP VIEW IF EXISTS overall_kpis;
CREATE VIEW overall_kpis AS SELECT count(*) planned_visits,sum(completed) completed_visits,sum(order_captured) productive_calls,
round(100.0*sum(completed)/nullif(count(*),0),2) visit_compliance_pct,
round(100.0*sum(order_captured)/nullif(sum(completed),0),2) strike_rate_pct,
round(100.0*sum(order_captured)/nullif(count(*),0),2) call_productivity_pct,
count(distinct case when order_captured=1 then outlet_id end) active_outlets FROM visits;
DROP VIEW IF EXISTS reconciliation;
CREATE VIEW reconciliation AS
WITH ids AS (SELECT order_id FROM sfa_orders UNION SELECT order_id FROM dms_orders UNION SELECT order_id FROM sap_orders)
SELECT ids.order_id,s.amount_vnd sfa_vnd,d.amount_vnd dms_vnd,p.amount_vnd sap_vnd,
CASE WHEN s.order_id IS NULL THEN 'MISSING_SFA' WHEN d.order_id IS NULL THEN 'MISSING_DMS' WHEN p.order_id IS NULL THEN 'MISSING_SAP'
WHEN s.amount_vnd<>d.amount_vnd OR d.amount_vnd<>p.amount_vnd THEN 'AMOUNT_MISMATCH' ELSE 'MATCH' END status
FROM ids LEFT JOIN sfa_orders s USING(order_id) LEFT JOIN dms_orders d USING(order_id) LEFT JOIN sap_orders p USING(order_id);
DROP VIEW IF EXISTS master_exceptions;
CREATE VIEW master_exceptions AS
SELECT outlet_id,'DUPLICATE_OUTLET' issue FROM master_upload_staging GROUP BY outlet_id HAVING count(*)>1
UNION ALL SELECT m.outlet_id,'INVALID_ROUTE_OR_ASSIGNMENT' FROM master_upload_staging m
WHERE NOT EXISTS (SELECT 1 FROM outlets o WHERE o.route=m.route AND o.sr=m.sr AND o.distributor=m.distributor AND o.region=m.region);
DROP VIEW IF EXISTS numeric_distribution;
CREATE VIEW numeric_distribution AS
SELECT l.sku,COUNT(DISTINCT s.outlet_id) buying_outlets,(SELECT COUNT(*) FROM outlets WHERE active=1) eligible_outlets,
ROUND(100.0*COUNT(DISTINCT s.outlet_id)/NULLIF((SELECT COUNT(*) FROM outlets WHERE active=1),0),2) nd_pct
FROM order_lines l JOIN sfa_orders s USING(order_id) GROUP BY l.sku;
