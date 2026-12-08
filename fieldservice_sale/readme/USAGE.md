- Go to Sales

- Create a new Quotation/Sale Order

- Set the FSM Location to be used

- On a Sale Order Line, select a product configured for field service
  orders

- Confirm the Sale Order

- Field Service orders linked to SO lines are created

- When a Field Service order is completed, the quantity delivered for its  
  linked sale order line will be updated to the quantity ordered,
  indicating this line is ready for invoicing.

**Cancelling and confirming a Sale Order again**

- Cancel a confirmed Sale Order: its Field Service orders that are still
  open move to *Cancelled*, with a note naming the sale. Completed
  orders keep their stage.
- Set the Sale Order back to Quotation and confirm it again: the lines
  whose Field Service order was cancelled get a new one. A line whose
  order was completed keeps it, with its delivered quantity, so nobody
  is sent for work already done. The cancelled orders stay linked to the
  Sale Order.
