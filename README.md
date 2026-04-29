# AWS Clearinghouse

AWS Clearinghouse is a serverless payment processing project built with Python and AWS Lambda. The system receives merchant transaction requests, validates merchant credentials, routes each transaction to the correct bank API, normalizes the bank response, and stores the transaction result in DynamoDB.

This project was developed to practice cloud backend development, serverless architecture, API integration, transaction processing, staging tests, and AWS deployment. Real API keys, merchant tokens, and bank credentials are not included in this public repository for security reasons.

## Features

- Serverless transaction processing with AWS Lambda
- Merchant credential validation
- Bank routing based on request data
- Support for multiple external bank API formats
- Normalized transaction responses
- DynamoDB transaction logging
- Retry handling for unavailable bank services
- Merchant simulator script
- Staging test script
- System design and process documentation

## Technologies Used

- Python
- AWS Lambda
- Amazon DynamoDB
- API Gateway / Lambda Function URL
- GitHub Actions
- Postman
- Draw.io

## Project Structure

```text
aws-Clearinghouse/
├── src/
│   └── lambda_function.py
├── scripts/
│   └── merchant_simulator.py
├── tests/
│   └── test_staging.py
├── docs/
│   ├── DBDesign.md
│   ├── requirements.md
│   ├── Process Diagram.drawio.pdf
│   └── System Context.drawio.pdf
├── .env.example
├── .gitignore
└── README.md
```

## Environment Variables

This project uses environment variables for API URLs, merchant test credentials, and bank credentials. Real credentials are not stored in this repository.

The required variables are listed in `.env.example`.

## Running the Merchant Simulator

The merchant simulator sends sample transaction requests to the deployed clearinghouse endpoint.

```bash
python scripts/merchant_simulator.py
```

Before running it locally, configure the required environment variables.

## Running the Staging Tests

The staging test script sends test requests to the staging endpoint and checks the returned transaction status.

```bash
python tests/test_staging.py
```

## Testing With Postman

The deployed AWS Lambda/API Gateway endpoint can be tested with Postman using a `POST` request.

Example request body:

```json
{
  "bank": "Example Bank",
  "merchant_name": "Example Merchant",
  "merchant_token": "example-token",
  "card_holder": "Test User",
  "cc_number": "4111111111111111",
  "card_type": "debit",
  "cvv": "123",
  "exp_date": "04/28",
  "amount": "25.00",
  "card_zip": "84001",
  "timestamp": "2026-04-24T12:00:00Z"
}
```

Possible responses include:

```text
Approved.
Declined - Insufficient Funds.
Declined - Invalid Merchant Credentials.
Declined - Invalid Bank or Card Information.
Error - Bank Not Available.
Error - Bank Not Supported.
```

## Documentation

Additional project documentation is available in the `docs` folder:

- [Requirements](./docs/requirements.md)
- [Database Design](./docs/DBDesign.md)
- [System Context Diagram](./docs/System%20Context.drawio.pdf)
- [Process Diagram](./docs/Process%20Diagram.drawio.pdf)

## Security Note

This public version removes real API keys, merchant tokens, passwords, and bank credentials. The deployed AWS version uses environment variables configured directly in AWS.

## Author

David Molina Gerboles

## License

This project is for academic purposes.
