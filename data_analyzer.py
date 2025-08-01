import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

class FinancialDataAnalyzer:
    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)
        self.normalize_data()
    
    def normalize_data(self):
        """Normalize and clean the dataset"""
        # Convert timestamp
        self.df['Timestamp'] = pd.to_datetime(self.df['Timestamp'])
        
        # Extract time features
        self.df['Day'] = self.df['Timestamp'].dt.day
        self.df['DayOfWeek'] = self.df['Timestamp'].dt.day_name()
        self.df['Week'] = self.df['Timestamp'].dt.isocalendar().week
        self.df['Hour'] = self.df['Timestamp'].dt.hour
        self.df['Month'] = self.df['Timestamp'].dt.month
        
        # Normalize boolean columns
        self.df['Fraud Flag'] = self.df['Fraud Flag'].astype(bool)
        
        # Clean geolocation data
        self.df['Latitude'] = self.df['Geolocation (Latitude/Longitude)'].str.extract(r'([\d.-]+)').astype(float)
        self.df['Longitude'] = self.df['Geolocation (Latitude/Longitude)'].str.extract(r'([\d.-]+) N, ([\d.-]+)')[1].astype(float)
    
    def get_transaction_patterns(self) -> Dict:
        """Analyze transaction patterns"""
        patterns = {}
        
        # Monthly debit patterns
        debit_data = self.df[self.df['Transaction Type'].isin(['Withdrawal', 'Transfer'])]
        day_patterns = debit_data.groupby('Day').size()
        total_debits = len(debit_data)
        
        patterns['monthly_debit'] = {
            'third_day_percentage': round((day_patterns.get(3, 0) / total_debits) * 100, 2),
            'daily_distribution': day_patterns.to_dict()
        }
        
        # Weekly credit patterns
        credit_data = self.df[self.df['Transaction Type'] == 'Deposit']
        credit_data['IsLastWeek'] = credit_data['Day'] > 21
        last_week_credits = len(credit_data[credit_data['IsLastWeek']])
        total_credits = len(credit_data)
        
        patterns['weekly_credit'] = {
            'last_week_percentage': round((last_week_credits / total_credits) * 100, 2)
        }
        
        # Weekend stock market pattern
        friday_evening = self.df[
            (self.df['DayOfWeek'] == 'Friday') & 
            (self.df['Hour'] >= 17) & 
            (self.df['Transaction Type'] == 'Deposit')
        ]
        
        monday_morning = self.df[
            (self.df['DayOfWeek'] == 'Monday') & 
            (self.df['Hour'] < 12) & 
            (self.df['Transaction Type'] == 'Withdrawal')
        ]
        
        patterns['stock_market_pattern'] = {
            'friday_evening_deposits': len(friday_evening),
            'monday_morning_withdrawals': len(monday_morning),
            'correlation_strength': 'High' if len(friday_evening) > 10 and len(monday_morning) > 10 else 'Low'
        }
        
        return patterns
    
    def get_aggregated_stats(self) -> Dict:
        """Get comprehensive aggregated statistics"""
        stats = {}
        
        # Transaction status
        status_counts = self.df['Transaction Status'].value_counts()
        total = len(self.df)
        stats['transaction_status'] = {
            'success_rate': round((status_counts.get('Success', 0) / total) * 100, 2),
            'failure_rate': round((status_counts.get('Failed', 0) / total) * 100, 2)
        }
        
        # Transaction types
        type_counts = self.df['Transaction Type'].value_counts()
        stats['transaction_types'] = {
            'withdrawal': round((type_counts.get('Withdrawal', 0) / total) * 100, 2),
            'deposit': round((type_counts.get('Deposit', 0) / total) * 100, 2),
            'transfer': round((type_counts.get('Transfer', 0) / total) * 100, 2)
        }
        
        # Device usage
        device_counts = self.df['Device Used'].value_counts()
        stats['device_usage'] = {
            'mobile': round((device_counts.get('Mobile', 0) / total) * 100, 2),
            'desktop': round((device_counts.get('Desktop', 0) / total) * 100, 2)
        }
        
        # Amount statistics
        amounts = self.df['Transaction Amount']
        stats['amount_stats'] = {
            'min': round(amounts.min(), 2),
            'max': round(amounts.max(), 2),
            'average': round(amounts.mean(), 2),
            'median': round(amounts.median(), 2),
            'std_dev': round(amounts.std(), 2)
        }
        
        # Fraud analysis
        fraud_counts = self.df['Fraud Flag'].value_counts()
        stats['fraud_analysis'] = {
            'fraud_rate': round((fraud_counts.get(True, 0) / total) * 100, 2),
            'legitimate_rate': round((fraud_counts.get(False, 0) / total) * 100, 2)
        }
        
        return stats