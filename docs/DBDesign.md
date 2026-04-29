# DynamoDB Database Design

## Data Organization

### Merchant Table

The `Merchant` table stores merchant authentication information.

**Partition Key:** `Name` (String)

**Attributes:**
- `Token`

**Rationale:**
The payment API uses this table to validate merchant credentials before processing a transaction. When a request arrives, the Lambda function queries the merchant by `Name` and checks that the submitted `merchant_token` matches the stored `Token`.

---

### Bank Table

The `Bank` table stores supported bank information.

**Partition Key:** `Bank` (String)

**Attributes:**
- Bank name / bank identifier information

**Rationale:**
This table represents the banks that can participate in the clearinghouse system. The Lambda function also contains bank-specific configuration so it can route requests to the correct external bank API.

---

### MerchantBankAccount Table

The `MerchantBankAccount` table stores merchant bank account information.

**Partition Key:** merchant/account identifier

**Attributes:**
- Merchant bank account information
- Bank relationship information

**Rationale:**
This table separates merchant account details from merchant authentication. Keeping account data separate from login/token data makes the design easier to manage and supports merchants having separate banking relationships.

---

### Transaction Table

The `Transaction` table stores transaction log records.

**Partition Key:** `MerchantName` (String)

**Sort Key:** `TransactionId` (String)

**Attributes:**
- `Amount`
- `BankName`
- `DateTime`
- `Last4`
- `Status`

**Rationale:**
Each transaction is grouped under the merchant that submitted it. The `TransactionId` uniquely identifies each transaction using the merchant name, timestamp, and last four digits of the card number. This table is used for transaction history, auditing, debugging, and reporting.

---

## PCI Compliance Considerations

The system does not intentionally store full credit card numbers in the transaction log. Instead, the transaction table stores:

- `Last4`
- Transaction amount
- Bank name
- Date/time
- Final transaction status

Only the last four digits of the card number are stored for identification and reporting. This reduces the amount of sensitive cardholder data stored in DynamoDB and supports safer payment-processing practices.
