from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime

# Authentication models
class UserBase(BaseModel):
    username: str
    bank_branch_number: int

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str
    bank_branch_number: int

class ForgotPasswordRequest(BaseModel):
    username: str
    bank_branch_number: int

class ResetPasswordRequest(BaseModel):
    username: str
    bank_branch_number: int
    new_password: str

class User(UserBase):
    pass

class Token(BaseModel):
    access_token: str
    token_type: str

# API Response models
class TransactionStatusResponse(BaseModel):
    success_percentage: float
    failed_percentage: float
    total_transactions: int
    user_branch: int

class TransactionTypesResponse(BaseModel):
    withdrawal_percentage: float
    deposit_percentage: float
    transfer_percentage: float
    total_transactions: int
    user_branch: int

class DeviceUsageResponse(BaseModel):
    mobile_percentage: float
    desktop_percentage: float
    total_transactions: int
    user_branch: int

class TransactionAmountsResponse(BaseModel):
    min_amount: float
    max_amount: float
    average_amount: float
    median_amount: float
    total_volume: float
    user_branch: int

class FraudAnalysisResponse(BaseModel):
    fraud_percentage: float
    legitimate_percentage: float
    total_transactions: int
    user_branch: int

class MonthlyDebitPatternsResponse(BaseModel):
    third_day_debit_percentage: float
    daily_patterns: Dict[str, int]
    total_debit_transactions: int
    user_branch: int

class WeeklyCreditPatternsResponse(BaseModel):
    last_week_credit_percentage: float
    total_credit_transactions: int
    last_week_transactions: int
    user_branch: int

class WeekendActivityResponse(BaseModel):
    friday_evening_deposits: int
    friday_evening_percentage: float
    monday_morning_withdrawals: int
    monday_morning_percentage: float
    pattern_correlation: str
    user_branch: int

class DashboardSummaryResponse(BaseModel):
    total_transactions: int
    total_volume: float
    unique_accounts: int
    date_range: Dict[str, str]
    network_slices: List[str]
    average_latency: float
    average_bandwidth: float
    user_branch: int
    authenticated_user: str
