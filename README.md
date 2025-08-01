# Financial Data Aggregator API

A FastAPI-based backend service that aggregates and analyzes financial transaction data, providing insights through RESTful APIs with secure authentication.

## Features

### 🔐 Authentication System

- **User Registration & Login**: Secure JWT-based authentication
- **Bank Branch Validation**: Multi-branch support with validation
- **Password Reset**: Forgot password functionality
- **HTTP-Only Cookies**: Secure token storage in browser cookies
- **Session Management**: Automatic logout and token expiration

### 📊 Transaction Analysis

- **Transaction Status**: Success/failure rates analysis
- **Transaction Types**: Distribution of withdrawal/deposit/transfer
- **Device Usage Analytics**: Mobile vs Desktop usage patterns
- **Fraud Detection**: Comprehensive fraud percentage analysis
- **Amount Statistics**: Min, max, average, median transaction amounts

### 🔍 Pattern Recognition

- **Monthly Debit Patterns**: 3rd day of month analysis
- **Weekly Credit Patterns**: Last week of month trends
- **Weekend Stock Market Activity**: Friday evening deposits, Monday morning withdrawals
- **Top Account Analysis**: Most active senders and receivers

### 🎯 Advanced Analytics

- **Dashboard Summary**: Complete overview with network metrics
- **Account Activity**: Top sender/receiver identification
- **Geographic Analysis**: Location-based transaction patterns
- **Network Performance**: Latency and bandwidth analytics

## API Endpoints

### 🔐 Authentication Endpoints

#### Register User

```http
POST /auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "password": "secure123",
  "bank_branch_number": 101
}
```

**Response:**

```json
{
  "message": "User registered successfully",
  "username": "john_doe"
}
```

#### Login

```http
POST /auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "secure123",
  "bank_branch_number": 101
}
```

**Response:**

```json
{
  "message": "Login successful",
  "username": "john_doe",
  "bank_branch": 101
}
```

_Note: JWT token is automatically stored in HTTP-only cookies_

#### Logout

```http
POST /auth/logout
```

**Response:**

```json
{
  "message": "Logout successful"
}
```

#### Forgot Password

```http
POST /auth/forgot-password
Content-Type: application/json

{
  "username": "john_doe",
  "bank_branch_number": 101
}
```

#### Reset Password

```http
POST /auth/reset-password
Content-Type: application/json

{
  "username": "john_doe",
  "bank_branch_number": 101,
  "new_password": "newpassword123"
}
```

#### Get Current User

```http
GET /auth/me
```

#### Get Valid Branches

```http
GET /auth/branches
```

**Response:**

```json
{
  "valid_branches": [101, 102, 103, 104, 105]
}
```

### 📊 Core Analytics (Protected Routes)

#### Transaction Status Analysis

```http
GET /api/transaction-status
```

**Response:**

```json
{
  "success_percentage": 75.5,
  "failed_percentage": 24.5,
  "total_transactions": 1000,
  "user_branch": 101
}
```

#### Transaction Types Distribution

```http
GET /api/transaction-types
```

**Response:**

```json
{
  "withdrawal_percentage": 35.2,
  "deposit_percentage": 40.8,
  "transfer_percentage": 24.0,
  "total_transactions": 1000,
  "user_branch": 101
}
```

#### Device Usage Analytics

```http
GET /api/device-usage
```

**Response:**

```json
{
  "mobile_percentage": 68.5,
  "desktop_percentage": 31.5,
  "total_transactions": 1000,
  "user_branch": 101
}
```

#### Transaction Amount Statistics

```http
GET /api/transaction-amounts
```

**Response:**

```json
{
  "min_amount": 10.5,
  "max_amount": 5000.0,
  "average_amount": 567.89,
  "median_amount": 450.0,
  "total_volume": 567890.5,
  "user_branch": 101
}
```

#### Fraud Analysis

```http
GET /api/fraud-analysis
```

**Response:**

```json
{
  "fraud_percentage": 12.3,
  "legitimate_percentage": 87.7,
  "total_transactions": 1000,
  "user_branch": 101
}
```

### 🔍 Pattern Analysis

#### Monthly Debit Patterns

```http
GET /api/patterns/monthly-debit
```

**Response:**

```json
{
  "third_day_debit_percentage": 20.5,
  "daily_patterns": {
    "1": 15,
    "2": 18,
    "3": 45,
    "4": 22
  },
  "total_debit_transactions": 220,
  "user_branch": 101
}
```

#### Weekly Credit Patterns

```http
GET /api/patterns/weekly-credit
```

**Response:**

```json
{
  "last_week_credit_percentage": 30.2,
  "total_credit_transactions": 408,
  "last_week_transactions": 123,
  "user_branch": 101
}
```

#### Weekend Activity Patterns

```http
GET /api/patterns/weekend-activity
```

**Response:**

```json
{
  "friday_evening_deposits": 25,
  "friday_evening_percentage": 2.5,
  "monday_morning_withdrawals": 18,
  "monday_morning_percentage": 1.8,
  "pattern_correlation": "Stock market activity pattern detected",
  "user_branch": 101
}
```

### 🎯 Advanced Analytics

#### Top Accounts Analysis

```http
GET /api/top-accounts
```

**Response:**

```json
{
  "top_sender": {
    "account_id": "ACC12345",
    "transaction_count": 45,
    "total_amount_sent": 25430.5,
    "average_amount_sent": 565.12,
    "percentage_of_total": 4.2
  },
  "top_receiver": {
    "account_id": "ACC67890",
    "transaction_count": 38,
    "total_amount_received": 19850.75,
    "average_amount_received": 522.39,
    "percentage_of_total": 3.5
  },
  "total_transactions": 1000,
  "user_branch": 101
}
```

#### Dashboard Summary

```http
GET /api/dashboard-summary
```

**Response:**

```json
{
  "total_transactions": 1000,
  "total_volume": 567890.5,
  "unique_accounts": 245,
  "date_range": {
    "start": "2025-01-01T00:00:00",
    "end": "2025-01-17T23:59:59"
  },
  "network_slices": ["Slice1", "Slice2", "Slice3"],
  "average_latency": 8.5,
  "average_bandwidth": 145.2,
  "user_branch": 101,
  "authenticated_user": "john_doe"
}
```

## Setup & Installation

### Prerequisites

- Python 3.8+
- MongoDB Atlas account (or local MongoDB)
- CSV transaction data file

### 1. Clone Repository

```bash
git clone https://github.com/rajan-shubham/HSBC-Analytics
cd financial-data-aggregator
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Setup

Create a `.env` file (optional):

```env
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/database?retryWrites=true&w=majority&ssl=true
SECRET_KEY=your-secret-key
```

### 5. Data Setup

Place your `transaction_data.csv` file in the root directory with columns:

- Transaction ID
- Sender Account ID
- Receiver Account ID
- Transaction Amount
- Transaction Type
- Timestamp
- Transaction Status
- Fraud Flag
- Geolocation (Latitude/Longitude)
- Device Used
- Network Slice ID
- Latency (ms)
- Slice Bandwidth (Mbps)
- PIN Code

### 6. Run the Server

```bash
python3 run.py
```

### 7. Access API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Frontend Integration

### React/JavaScript Setup

```javascript
import axios from "axios";

// Configure Axios for cookie-based authentication
axios.defaults.withCredentials = true;
axios.defaults.baseURL = "http://localhost:8000";

const api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

// Login example
const login = async (credentials) => {
  const response = await api.post("/auth/login", credentials);
  return response.data;
};

// Fetch protected data
const getTransactionStatus = async () => {
  const response = await api.get("/api/transaction-status");
  return response.data;
};
```

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **HTTP-Only Cookies**: Prevents XSS attacks
- **CORS Configuration**: Secure cross-origin requests
- **Password Hashing**: Bcrypt encryption
- **Branch Validation**: Multi-tenant security
- **Session Management**: Automatic token expiration

## Data Insights

The API automatically detects and analyzes:

- **Behavioral Patterns**: 20% of debit transactions occur on the 3rd day of month
- **Credit Trends**: 30% of credits happen in the last week of month
- **Market Patterns**: Stock market activity (Friday evening deposits, Monday morning withdrawals)
- **Fraud Detection**: Real-time fraud percentage monitoring
- **Device Preferences**: Mobile vs Desktop usage analytics
- **Network Performance**: Latency and bandwidth optimization insights

## Valid Bank Branches

- 101, 102, 103, 104, 105

## CORS Configuration

Frontend integration ready with CORS middleware configured for:

- `http://localhost:5173` (Vite/React)
- `http://127.0.0.1:5173`

## Error Handling

All endpoints return standardized error responses:

```json
{
  "detail": "Error message",
  "status_code": 400
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Author

Shubham Kumar
