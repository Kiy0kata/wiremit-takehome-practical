CREATE TABLE customers (
  customer_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recipients (
  recipient_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id BIGINT NOT NULL,
  first_name VARCHAR(100) NOT NULL,
  last_name VARCHAR(100) NOT NULL,
  phone_number VARCHAR(30) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

  CONSTRAINT fk_recipient_customer
      FOREIGN KEY (customer_id)
      REFERENCES customers(customer_id),

  CONSTRAINT uq_recipient_customer
      UNIQUE (recipient_id, customer_id)
);

CREATE TABLE transfers (
  transfer_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  customer_id BIGINT NOT NULL,
  recipient_id BIGINT NOT NULL,

  amount NUMERIC(12,2) NOT NULL,
  fee NUMERIC(12,2) NOT NULL,
  total NUMERIC(12,2) NOT NULL,

  status VARCHAR(20) NOT NULL DEFAULT 'PENDING',

  created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

  CONSTRAINT fk_transfer_customer
      FOREIGN KEY (customer_id)
      REFERENCES customers(customer_id),
  

  CONSTRAINT fk_transfer_recipient
      FOREIGN KEY (recipient_id, customer_id)
      REFERENCES recipients(recipient_id, customer_id),

  CONSTRAINT chk_transfer_amount
      CHECK (amount BETWEEN 10.00 AND 1000.00),

  CONSTRAINT chk_transfer_fee
      CHECK (fee >= 2.00),
  
  CONSTRAINT chk_transfer_total
      CHECK (total = amount + fee),

  CONSTRAINT chk_transfer_status
    CHECK  (
      status IN (
        'PENDING',
        'PAID',
        'FAILED',
        'CANCELLED'
      )
    )

);

CREATE INDEX idx_transfers_customer
ON transfers(customer_id);

CREATE INDEX idx_transfers_status_created
ON transfers(status, created_at DESC);
