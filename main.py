from fastapi import FastAPI, HTTPException, Depends, status, Response
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import uvicorn

from auth import (
    init_db, authenticate_user, create_access_token, get_current_user, 
    create_user, reset_user_password, verify_user_exists,
    User, UserCreate, UserLogin, ForgotPasswordRequest, ResetPasswordRequest,
    Token, VALID_BRANCHES, ACCESS_TOKEN_EXPIRE_MINUTES
)

app = FastAPI(title="Financial Data Aggregator API", version="1.0.0")

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    load_data()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global data variable
df = None

def load_data():
    global df
    try:
        df = pd.read_csv("transaction_data.csv")
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df['Day'] = df['Timestamp'].dt.day
        df['DayOfWeek'] = df['Timestamp'].dt.day_name()
        df['Week'] = df['Timestamp'].dt.isocalendar().week
        df['Hour'] = df['Timestamp'].dt.hour
        print("Data loaded successfully")
    except Exception as e:
        print(f"Error loading data: {e}")

# Authentication endpoints
@app.post("/auth/register")
async def register(user: UserCreate):
    if user.bank_branch_number not in VALID_BRANCHES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid branch number. Valid branches: {VALID_BRANCHES}"
        )
    
    if create_user(user):
        return {"message": "User registered successfully", "username": user.username}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists or registration failed"
        )

@app.post("/auth/login")
async def login(user_credentials: UserLogin, response: Response):
    user = authenticate_user(
        user_credentials.username, 
        user_credentials.password, 
        user_credentials.bank_branch_number
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username, password, or branch number",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    # Set token as HTTP-only cookie only
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True,
        secure=False,
        samesite="lax",
        domain=None
    )
    
    return {
        "message": "Login successful",
        "username": user.username,
        "bank_branch": user.bank_branch_number
    }

@app.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logout successful"}

@app.post("/auth/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    if request.bank_branch_number not in VALID_BRANCHES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid branch number. Valid branches: {VALID_BRANCHES}"
        )
    
    if verify_user_exists(request.username, request.bank_branch_number):
        return {
            "message": "User verified. You can now reset your password.",
            "username": request.username,
            "reset_allowed": True
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with provided username and branch number"
        )

@app.post("/auth/reset-password")
async def reset_password(request: ResetPasswordRequest):
    if request.bank_branch_number not in VALID_BRANCHES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid branch number. Valid branches: {VALID_BRANCHES}"
        )
    
    if len(request.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long"
        )
    
    if reset_user_password(request.username, request.bank_branch_number, request.new_password):
        return {"message": "Password reset successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or password reset failed"
        )

@app.get("/auth/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@app.get("/auth/branches")
async def get_valid_branches():
    return {"valid_branches": VALID_BRANCHES}

# Protected API endpoints
@app.get("/")
async def root():
    return {"message": "Financial Data Aggregator API - Please authenticate to access endpoints"}

@app.get("/api/transaction-status")
async def get_transaction_status(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    status_counts = df['Transaction Status'].value_counts()
    total = len(df)
    
    return {
        "success_percentage": round((status_counts.get('Success', 0) / total) * 100, 2),
        "failed_percentage": round((status_counts.get('Failed', 0) / total) * 100, 2),
        "total_transactions": total,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/transaction-types")
async def get_transaction_types(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    type_counts = df['Transaction Type'].value_counts()
    total = len(df)
    
    return {
        "withdrawal_percentage": round((type_counts.get('Withdrawal', 0) / total) * 100, 2),
        "deposit_percentage": round((type_counts.get('Deposit', 0) / total) * 100, 2),
        "transfer_percentage": round((type_counts.get('Transfer', 0) / total) * 100, 2),
        "total_transactions": total,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/device-usage")
async def get_device_usage(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    device_counts = df['Device Used'].value_counts()
    total = len(df)
    
    return {
        "mobile_percentage": round((device_counts.get('Mobile', 0) / total) * 100, 2),
        "desktop_percentage": round((device_counts.get('Desktop', 0) / total) * 100, 2),
        "total_transactions": total,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/transaction-amounts")
async def get_transaction_amounts(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    amounts = df['Transaction Amount']
    
    return {
        "min_amount": round(amounts.min(), 2),
        "max_amount": round(amounts.max(), 2),
        "average_amount": round(amounts.mean(), 2),
        "median_amount": round(amounts.median(), 2),
        "total_volume": round(amounts.sum(), 2),
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/fraud-analysis")
async def get_fraud_analysis(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    fraud_counts = df['Fraud Flag'].value_counts()
    total = len(df)
    
    return {
        "fraud_percentage": round((fraud_counts.get(True, 0) / total) * 100, 2),
        "legitimate_percentage": round((fraud_counts.get(False, 0) / total) * 100, 2),
        "total_transactions": total,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/patterns/monthly-debit")
async def get_monthly_debit_patterns(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    debit_data = df[df['Transaction Type'].isin(['Withdrawal', 'Transfer'])]
    day_patterns = debit_data.groupby('Day').size()
    total_debits = len(debit_data)
    
    third_day_count = day_patterns.get(3, 0)
    third_day_percentage = round((third_day_count / total_debits) * 100, 2)
    
    return {
        "third_day_debit_percentage": third_day_percentage,
        "daily_patterns": {str(day): count for day, count in day_patterns.items()},
        "total_debit_transactions": total_debits,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/patterns/weekly-credit")
async def get_weekly_credit_patterns(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    credit_data = df[df['Transaction Type'] == 'Deposit']
    credit_data = credit_data.copy()
    credit_data['IsLastWeek'] = credit_data['Day'] > 21
    last_week_credits = credit_data[credit_data['IsLastWeek']]
    
    total_credits = len(credit_data)
    last_week_count = len(last_week_credits)
    last_week_percentage = round((last_week_count / total_credits) * 100, 2)
    
    return {
        "last_week_credit_percentage": last_week_percentage,
        "total_credit_transactions": total_credits,
        "last_week_transactions": last_week_count,
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/patterns/weekend-activity")
async def get_weekend_activity_patterns(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    friday_evening = df[
        (df['DayOfWeek'] == 'Friday') & 
        (df['Hour'] >= 17) & 
        (df['Transaction Type'] == 'Deposit')
    ]
    
    monday_morning = df[
        (df['DayOfWeek'] == 'Monday') & 
        (df['Hour'] < 12) & 
        (df['Transaction Type'] == 'Withdrawal')
    ]
    
    total_transactions = len(df)
    
    return {
        "friday_evening_deposits": len(friday_evening),
        "friday_evening_percentage": round((len(friday_evening) / total_transactions) * 100, 2),
        "monday_morning_withdrawals": len(monday_morning),
        "monday_morning_percentage": round((len(monday_morning) / total_transactions) * 100, 2),
        "pattern_correlation": "Stock market activity pattern detected" if len(friday_evening) > 0 and len(monday_morning) > 0 else "No clear pattern",
        "user_branch": current_user.bank_branch_number
    }

@app.get("/api/dashboard-summary")
async def get_dashboard_summary(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    return {
        "total_transactions": len(df),
        "total_volume": round(df['Transaction Amount'].sum(), 2),
        "unique_accounts": len(set(df['Sender Account ID'].tolist() + df['Receiver Account ID'].tolist())),
        "date_range": {
            "start": df['Timestamp'].min().isoformat(),
            "end": df['Timestamp'].max().isoformat()
        },
        "network_slices": df['Network Slice ID'].unique().tolist(),
        "average_latency": round(df['Latency (ms)'].mean(), 2),
        "average_bandwidth": round(df['Slice Bandwidth (Mbps)'].mean(), 2),
        "user_branch": current_user.bank_branch_number,
        "authenticated_user": current_user.username
    }

@app.get("/api/top-accounts")
async def get_top_accounts(current_user: User = Depends(get_current_user)):
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Find top sender (most transactions sent)
    sender_counts = df['Sender Account ID'].value_counts()
    top_sender_id = sender_counts.index[0]
    top_sender_count = sender_counts.iloc[0]
    
    # Find top receiver (most transactions received)
    receiver_counts = df['Receiver Account ID'].value_counts()
    top_receiver_id = receiver_counts.index[0]
    top_receiver_count = receiver_counts.iloc[0]
    
    # Get additional stats for top sender
    sender_transactions = df[df['Sender Account ID'] == top_sender_id]
    sender_total_amount = sender_transactions['Transaction Amount'].sum()
    sender_avg_amount = sender_transactions['Transaction Amount'].mean()
    
    # Get additional stats for top receiver
    receiver_transactions = df[df['Receiver Account ID'] == top_receiver_id]
    receiver_total_amount = receiver_transactions['Transaction Amount'].sum()
    receiver_avg_amount = receiver_transactions['Transaction Amount'].mean()
    
    return {
        "top_sender": {
            "account_id": top_sender_id,
            "transaction_count": int(top_sender_count),
            "total_amount_sent": round(sender_total_amount, 2),
            "average_amount_sent": round(sender_avg_amount, 2),
            "percentage_of_total": round((top_sender_count / len(df)) * 100, 2)
        },
        "top_receiver": {
            "account_id": top_receiver_id,
            "transaction_count": int(top_receiver_count),
            "total_amount_received": round(receiver_total_amount, 2),
            "average_amount_received": round(receiver_avg_amount, 2),
            "percentage_of_total": round((top_receiver_count / len(df)) * 100, 2)
        },
        "total_transactions": len(df),
        "user_branch": current_user.bank_branch_number
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
