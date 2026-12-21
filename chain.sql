-- визит -> заявка -> бронь -> первая предоплата
SELECT
    l.source || '/' || l.account || '/' || l.external_id AS lead,
    v.utm_source,
    v.visited_at,
    l.created_at AS lead_at,
    b.id AS booking,
    c.cancelled_at,
    fp.paid_at AS first_paid_at
FROM leads l
LEFT JOIN visits v ON v.id = l.visit_id
LEFT JOIN bookings b
       ON b.lead_source = l.source
      AND b.lead_account = l.account
      AND b.lead_external_id = l.external_id
LEFT JOIN cancellations c ON c.booking_id = b.id
LEFT JOIN first_payments fp ON fp.booking_id = b.id
ORDER BY l.created_at, b.id;
