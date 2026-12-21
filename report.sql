-- день по Москве, продажа относится к дате первой предоплаты
WITH daily AS (
    SELECT date(created_at, '+3 hours') AS day, 1 AS leads, 0 AS prepayments, 0 AS house_nights
    FROM leads

    UNION ALL

    SELECT date(fp.paid_at, '+3 hours'), 0, 1, b.houses * b.nights
    FROM first_payments fp
    JOIN bookings b ON b.id = fp.booking_id
)
SELECT day, SUM(leads) AS leads, SUM(prepayments) AS prepayments, SUM(house_nights) AS house_nights
FROM daily
GROUP BY day
ORDER BY day;
