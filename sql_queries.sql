-- Monthly revenue
SELECT substr(booking_date,1,7) month, ROUND(SUM(fare),2) revenue FROM rides
WHERE ride_status='Completed' GROUP BY month ORDER BY month;
-- Cancellation rate
SELECT ROUND(100.0*SUM(CASE WHEN ride_status='Cancelled' THEN 1 ELSE 0 END)/COUNT(*),2) cancellation_pct FROM rides;
-- Vehicle-wise rides
SELECT vehicle_type,COUNT(*) bookings,ROUND(AVG(distance_km),2) avg_distance FROM rides GROUP BY vehicle_type;
-- Repeat customers
SELECT customer_id,customer_name,COUNT(*) rides FROM rides WHERE ride_status='Completed'
GROUP BY customer_id,customer_name HAVING COUNT(*)>1 ORDER BY rides DESC;
