--QUERY A: listing PENDING transfers older than 1 hour, including customer and recipient names.

SELECT
    t.transfer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    r.first_name || ' ' || r.last_name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.status,
    t.created_at
    
FROM transfers t

JOIN customers c
    ON t.customer_id = c.customer_id

JOIN recipients r
    ON t.recipient_id = r.recipient_id

WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'

ORDER BY t.created_at ASC;

--QUERY B shows total trans amounts and fees/ customer for the current month, highest total trans amount first

SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,

    SUM(t.amount) AS total_transfer_amount,

    SUM(t.fee) AS total_fees

FROM customers c

JOIN transfers t
    ON c.customer_id = t.customer_id

WHERE t.created_at >= DATE_TRUNC('month', CURRENT_TIMESTAMP)
  AND t.created_at < DATE_TRUNC('month', CURRENT_TIMESTAMP) + INTERVAL '1 month'

GROUP BY
    c.customer_id,
    c.first_name,
    c.last_name

ORDER BY total_transfer_amount DESC;

--query c list customer who never sent a transfer.
SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    c.email

FROM customers c

WHERE NOT EXISTS (
  SELECT 1
  FROM transfers t
  WHERE t.customer_id = c.customer_id
)

ORDER BY c.customer_id;
