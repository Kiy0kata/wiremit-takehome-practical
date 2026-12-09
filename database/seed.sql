INSERT INTO customers
(customer_id, first_name, last_name, email)
OVERRIDING SYSTEM VALUE
VALUES
(1, 'Tinashe', 'Moyo', 'tinashe@example.com'),
(2, 'Rudo', 'Ncube', 'rudo@example.com'),
(3, 'Brian', 'Dube', 'brian@example.com')
(4, 'Michael', 'Chirwa', 'michael@example.com');

INSERT INTO recipients
(recipient_id, customer_id, first_name, last_name, phone_number)
OVERRIDING SYSTEM VALUE
VALUES
(1,1, 'Grace', 'Moyo', '+263771111111'),
(2,1, 'Peter', 'Ndlovhu', '+263772222222'),
(3,2, 'Sarah', 'Sibanda', '+263773333333'),
(4,3, 'David', 'Mhlanga', '+263774444444');

INSERT INTO transfers
(transfer_id, customer_id, recipient_id,
amount, fee, total, status, created_at)
OVERRIDING SYSTEM VALUE
VALUES

--CUSTOMER 1
(1,1,1, 50.00, 2.00, 52.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),

(2,1,2, 100.00, 3.00, 103.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '3 days'),

(3,1,1, 66.67, 2.00, 68.67, 'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '1 day'),

(4,1,2, 150.00, 4.50, 154.50, 'FAILED', DATE_TRUNC('month', CURRENT_TIMESTAMP) - INTERVAL '2 days'),

-- CUSTOMER 2
(5,2,3, 10.00, 2.00, 12.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '30 minutes'),

(6,2,3, 200.00, 6.00, 206.00, 'FAILED', CURRENT_TIMESTAMP - INTERVAL '5 hours'),

(7,2,3, 75.00, 2.25, 77.25, 'PAID', CURRENT_TIMESTAMP - INTERVAL '2 days'),

--CUSTOMER 3
(8,3,4, 1000.00, 30.00, 1030.00, 'PAID', CURRENT_TIMESTAMP - INTERVAL '10 days'),

(9,3,4, 40.00, 2.00, 42.00, 'PENDING', CURRENT_TIMESTAMP - INTERVAL '90 minutes'),

(10,3,4, 20.00, 2.00, 22.00, 'PENDING', DATE_TRUNC('month', CURRENT_TIMESTAMP) - INTERVAL '2 days');

--synchronise identity sequences afetr explicit ids
SELECT setval(
  pg_get_serial_sequence('customers', 'customer_id'),
  (SELECT MAX(customer_id) FROM customers)
);

SELECT setval(
  pg_get_serial_sequence('recipients', 'recipient_id'),
  (SELECT MAX(recipient_id) FROM recipients)
);

SELECT setval(
  pg_get_serial_sequence('transfers', 'transfer_id'),
  (SELECT MAX(transfer_id) FROM transfers)
);
