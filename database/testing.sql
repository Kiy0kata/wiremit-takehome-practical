-- CHECK NUMBER OF CUSTOMERS
SELECT COUNT(*) AS customer_count
FROM customers;

--check number of recipients
SELECT COUNT(*) AS recipient_count
FROM recipients;

-- check numebr of trans--
SELECT COUNT(*) AS transfer_count
FROM transfers;

-- check distribution of transfer statuses
SELECT
	status,
	COUNT(*) AS number_of_transfers
FROM transfers
GROUP BY status
ORDER BY status;

-- inspect all tranfs with customer and recipient names
SELECT
	t.transfer_id,
	c.first_name AS customer,
	r.first_name AS recipient,
	t.amount,
	t.fee,
	t.total,
	t.status

FROM transfers t
JOIN customers c
	ON t.customer_id = c.customer_id
JOIN recipients r
	ON t.recipient_id = r.recipient_id
ORDER BY t.transfer_id;