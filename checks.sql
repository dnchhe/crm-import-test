-- что не сошлось между источниками
SELECT 'платёж без брони' AS problem, p.id AS ref
FROM payments p
LEFT JOIN bookings b ON b.id = p.booking_id
WHERE b.id IS NULL

UNION ALL

SELECT 'бронь без заявки', b.id
FROM bookings b
LEFT JOIN leads l
       ON l.source = b.lead_source
      AND l.account = b.lead_account
      AND l.external_id = b.lead_external_id
WHERE l.external_id IS NULL

UNION ALL

SELECT 'визит не найден', l.source || '/' || l.account || '/' || l.external_id
FROM leads l
LEFT JOIN visits v ON v.id = l.visit_id
WHERE l.visit_id IS NOT NULL AND v.id IS NULL

ORDER BY 1, 2;
