from decimal import Decimal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.database import get_connection
from app.fee import calculate_fee

app = FastAPI(title="Wiremit Transfers API")
class TransferRequest(BaseModel):
  customer_id: int = Field(alias="customer_id", gt=0)
  recipient_id: int = Field(alias="recipient_id", gt=0)
  amount: Decimal

@app.get("/health")
def health_check():
  try:
    with get_connection() as connection:
      with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
        
    return {"status": "ok"}
  
  except Exception:
    raise HTTPException(
      status_code=503,
      detail="Database connection unavailable"
    )
    
@app.post("/transfers", status_code=201)
def create_transfer(transfer: TransferRequest):
    amount = transfer.amount
    # Validate the transfer amount
    if not amount.is_finite() or amount < Decimal("10.00") or amount > Decimal("1000.00"):
        raise HTTPException(
            status_code=400,
            detail="Transfer amount must be between 10 and 1000 USD"
        )
    # Only allow amounts with two decimal places
    if amount.as_tuple().exponent < -2:
        raise HTTPException(
            status_code=400,
            detail="Transfer amount cannot have more than two decimal places"
        )
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                # Check whether the customer exists
                cursor.execute(
                    "SELECT 1 FROM customers WHERE customer_id = %s",
                    (transfer.customer_id,)
                )
                if cursor.fetchone() is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Customer does not exist"
                    )
                # Check whether the recipient belongs to this customer
                cursor.execute(
                    """
                    SELECT 1 FROM recipients
                    WHERE recipient_id = %s AND customer_id = %s
                    """,
                    (transfer.recipient_id, transfer.customer_id)
                )
                if cursor.fetchone() is None:
                    raise HTTPException(
                        status_code=400,
                        detail="Recipient does not belong to this customer"
                    )
                # Calculate the fee and total
                fee = calculate_fee(amount)
                total = amount + fee
                # Save the transfer in the database
                cursor.execute(
                    """
                    INSERT INTO transfers
                    (customer_id, recipient_id, amount, fee, total, status)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING transfer_id, customer_id, recipient_id,
                              amount, fee, total, status, created_at
                    """,
                    (
                        transfer.customer_id,
                        transfer.recipient_id,
                        amount,
                        fee,
                        total,
                        "PENDING"
                    )
                )
                saved_transfer = cursor.fetchone()
        # Return the saved transfer
        return {
            "transferId": saved_transfer[0],
            "customerId": saved_transfer[1],
            "recipientId": saved_transfer[2],
            "amount": saved_transfer[3],
            "fee": saved_transfer[4],
            "total": saved_transfer[5],
            "status": saved_transfer[6],
            "createdAt": saved_transfer[7]
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while creating the transfer"
        )

@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT transfer_id, customer_id, recipient_id,
                           amount, fee, total, status, created_at
                    FROM transfers
                    WHERE transfer_id = %s
                    """,
                    (transfer_id,)
                )
                transfer = cursor.fetchone()
                # Check whether the transfer exists
                if transfer is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Transfer not found"
                    )
        # Return the transfer details
        return {
            "transferId": transfer[0],
            "customerId": transfer[1],
            "recipientId": transfer[2],
            "amount": transfer[3],
            "fee": transfer[4],
            "total": transfer[5],
            "status": transfer[6],
            "createdAt": transfer[7]
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while retrieving the transfer"
        )

@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                # Find and lock the transfer
                cursor.execute(
                    """
                    SELECT transfer_id, customer_id, recipient_id,
                           amount, fee, total, status, created_at
                    FROM transfers
                    WHERE transfer_id = %s
                    FOR UPDATE
                    """,
                    (transfer_id,)
                )
                transfer = cursor.fetchone()
                # Check whether the transfer exists
                if transfer is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Transfer not found"
                    )
                # Only PENDING transfers can be cancelled
                if transfer[6] != "PENDING":
                    raise HTTPException(
                        status_code=409,
                        detail="Only PENDING transfers can be cancelled"
                    )
                # Update the transfer status
                cursor.execute(
                    """
                    UPDATE transfers
                    SET status = 'CANCELLED'
                    WHERE transfer_id = %s
                    RETURNING transfer_id, customer_id, recipient_id,
                              amount, fee, total, status, created_at
                    """,
                    (transfer_id,)
                )
                cancelled_transfer = cursor.fetchone()
        return {
            "transferId": cancelled_transfer[0],
            "customerId": cancelled_transfer[1],
            "recipientId": cancelled_transfer[2],
            "amount": cancelled_transfer[3],
            "fee": cancelled_transfer[4],
            "total": cancelled_transfer[5],
            "status": cancelled_transfer[6],
            "createdAt": cancelled_transfer[7]
        }
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while cancelling the transfer"
        )
        
@app.get("/customers/{customer_id}/transfers")
def get_customer_transfers(customer_id: int, status: str | None = None):
    try:
        # Validate the optional status filter
        allowed_statuses = {"PENDING", "PAID", "FAILED", "CANCELLED"}
        if status is not None:
            status = status.upper()
            if status not in allowed_statuses:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid status. Allowed values: PENDING, PAID, FAILED, CANCELLED"
                )
        with get_connection() as connection:
            with connection.cursor() as cursor:
                # Check whether the customer exists
                cursor.execute(
                    "SELECT 1 FROM customers WHERE customer_id = %s",
                    (customer_id,)
                )
                if cursor.fetchone() is None:
                    raise HTTPException(
                        status_code=404,
                        detail="Customer not found"
                    )
                # Retrieve transfers, optionally filtering by status
                if status is not None:
                    cursor.execute(
                        """
                        SELECT transfer_id, customer_id, recipient_id,
                               amount, fee, total, status, created_at
                        FROM transfers
                        WHERE customer_id = %s AND status = %s
                        ORDER BY created_at DESC
                        """,
                        (customer_id, status)
                    )
                else:
                    cursor.execute(
                        """
                        SELECT transfer_id, customer_id, recipient_id,
                               amount, fee, total, status, created_at
                        FROM transfers
                        WHERE customer_id = %s
                        ORDER BY created_at DESC
                        """,
                        (customer_id,)
                    )
                transfers = cursor.fetchall()
        # Return all matching transfers
        return [
            {
                "transferId": transfer[0],
                "customerId": transfer[1],
                "recipientId": transfer[2],
                "amount": transfer[3],
                "fee": transfer[4],
                "total": transfer[5],
                "status": transfer[6],
                "createdAt": transfer[7]
            }
            for transfer in transfers
        ]
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while retrieving customer transfers"
        )


