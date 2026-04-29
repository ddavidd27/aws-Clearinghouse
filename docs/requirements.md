Semester Project Requirements Document
Project Title: Credit Card Processor
Developer Name: David Molina Gerbolés


Business Context:
    This system is inded for small merchants, to allow them to accept credit card payments from customers regardless of the bank or card provider. The primary value of the system is to reduce reliance on cash transactions  while customers are able to pay, and knwo if the card goes through within seconds

Problem Statement:
    Small merchants usually face some challenges when someone is attempting to pay with card due to the complexity of interacting with multiple banks and crad providers. Additionally, customers expect immediate feedback, and not take ages to know if the crad was accpeted or not
     
Scope:
    The system will connect to an API that is connected to the bank so it can determine whether the credentials are correct or if the requested funds are available in the account.
    Each transaction will be an individual JSON payload containing every detail necessary to complete the transaction (name, credit card number, transaction amount, etc.), but with the data hashed so it does not leak.
    The system will also handle several error conditions, including invalid inputs, timeouts, or other types of failures.
    All transactions should be recorded in a local database for auditing and analysis purposes, for example, if money needs to be sent back.


Functional Requirements:
    1. The application will expose an API endpoint that merchants can call to submit credit or debit card transaction requests.
    2. The application will require each transaction request to be provided in a predefined JSON format containing all required transaction fields.
    3. The application will validate that the credit card information provided in the request matches the expected format and required fields.
    4. The API will return an authorization response indicating Accepted on success or Declined on failure.
    5. The application will verify that the requesting merchant is authorized to submit transaction requests.
    6. The application will determine the intended issuing bank based on the transaction data and route the request to the appropriate bank API.
    7. The application will process authorization responses received from the bank API.
    8. The application will limit declined transaction responses to predefined reasons, including Insufficient Funds and Do Not Honor.
    9. The application will detect and handle error conditions such as invalid input data or bank API timeouts.
    10. The application will record transaction details and authorization outcomes in a local database for auditing and reporting purposes.

Non-Functional Requirements:
    1. The application will be available with high uptime during normal operation to support continuous transaction processing.
    2. The application will scale to support multiple merchants and multiple issuing banks.
    3. The application will scale to handle a high volume of transaction requests per minute in a simulated environment.
    4. Logs will be retained to support auditing, debugging, and reporting needs.
    5. Access to transaction data will be restricted to authorized users only.
    6. Access to the API will be restricted using secure authentication mechanisms.
    7. The application will return authorization responses to merchants within a few seconds to support real-time point-of-sale transactions.
    8. The application will secure all network communication using HTTPS to protect sensitive transaction data.