import pandas as pd
from typing import List, Dict
from smart_finance_manager.core.models import Transaction, TransactionType, Category
from datetime import datetime, timedelta

class AnalyticsEngine:
    def __init__(self, transactions: List[Transaction]):
        self.df = self._to_dataframe(transactions)

    def _to_dataframe(self, transactions: List[Transaction]) -> pd.DataFrame:
        if not transactions:
            return pd.DataFrame(columns=['amount', 'category', 'type', 'date', 'description'])
        
        data = [{
            'amount': t.amount,
            'category': t.category.value,
            'type': t.transaction_type.value,
            'date': t.date,
            'description': t.description
        } for t in transactions]
        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        return df

    def get_spending_by_category(self) -> Dict[str, float]:
        if self.df.empty: return {}
        expenses = self.df[self.df['type'] == 'expense']
        if expenses.empty: return {}
        return expenses.groupby('category')['amount'].sum().to_dict()

    def get_monthly_trend(self) -> Dict[str, float]:
        if self.df.empty: return {}
        try:
            return self.df.resample('ME', on='date')['amount'].sum().to_dict()
        except:
            return self.df.resample('M', on='date')['amount'].sum().to_dict()

    def detect_anomalies(self) -> List[str]:
        insights = []
        if self.df.empty: return insights
        expenses = self.df[self.df['type'] == 'expense']
        if len(expenses) < 2: return insights
        avg_spending = expenses['amount'].mean()
        recent_spending = expenses[expenses['date'] > (datetime.now() - timedelta(days=30))]['amount'].sum()
        if recent_spending > avg_spending * 1.2:
            insights.append(f"تنبيه: مصروفاتك هذا الشهر زادت بنسبة {((recent_spending/avg_spending)-1)*100:.1f}% عن المعدل.")
        return insights

    def get_savings_rate(self) -> float:
        if self.df.empty: return 0.0
        income = self.df[self.df['type'] == 'income']['amount'].sum()
        expenses = self.df[self.df['type'] == 'expense']['amount'].sum()
        if income == 0: return 0.0
        return ((income - expenses) / income) * 100

    def detect_subscriptions(self) -> List[Dict]:
        if self.df.empty: return []
        expenses = self.df[self.df['type'] == 'expense']
        if expenses.empty: return []
        groups = expenses.groupby(['description', 'amount']).size().reset_index(name='count')
        subs = groups[groups['count'] >= 2]
        return subs.to_dict('records')

    def analyze_behavioral_patterns(self) -> List[str]:
        patterns = []
        if self.df.empty: return patterns
        expenses = self.df[self.df['type'] == 'expense'].copy()
        if expenses.empty: return patterns
        expenses['is_weekend'] = expenses['date'].dt.dayofweek.isin([4, 5])
        weekend_avg = expenses[expenses['is_weekend']]['amount'].mean()
        weekday_avg = expenses[~expenses['is_weekend']]['amount'].mean()
        if weekend_avg > weekday_avg * 1.5:
            patterns.append(f"تنبيه: صرفك في عطلة نهاية الأسبوع أعلى بنسبة {((weekend_avg/weekday_avg)-1)*100:.1f}% من أيام الأسبوع.")
        return patterns

    def calculate_health_score(self) -> Dict:
        if self.df.empty: return {"score": 0, "status": "No Data"}
        score = 0
        reasons = []
        savings_rate = self.get_savings_rate()
        if savings_rate >= 20:
            score += 40
            reasons.append("ممتاز! معدل ادخارك أعلى من 20%.")
        elif savings_rate > 0:
            score += (savings_rate / 20) * 40
            reasons.append("جيد، لكن يمكنك زيادة معدل الادخار.")
        else:
            reasons.append("تنبيه: مصروفاتك تتجاوز دخلك.")
        anomalies = self.detect_anomalies()
        if not anomalies:
            score += 30
            reasons.append("التزام ممتاز بالميزانية.")
        else:
            score += 10
            reasons.append("هناك بعض التجاوزات في الميزانية.")
        if len(self.df) > 10:
            score += 30
            reasons.append("لديك سجل مالي منتظم.")
        else:
            score += 15
            reasons.append("سجلك المالي لا يزال في بدايته.")
        status = "ممتاز" if score > 80 else "جيد" if score > 50 else "يحتاج تحسين"
        return {"score": round(score), "status": status, "reasons": reasons}

    def detect_money_leaks(self) -> List[Dict]:
        if self.df.empty: return []
        expenses = self.df[self.df['type'] == 'expense'].copy()
        if expenses.empty: return []
        summary = expenses.groupby('description')['amount'].agg(['count', 'sum', 'mean']).reset_index()
        summary.columns = ['description', 'count', 'total_sum', 'mean_amount']
        try:
            avg_monthly_spending = expenses.resample('ME', on='date')['amount'].sum().mean()
        except:
            avg_monthly_spending = expenses.resample('M', on='date')['amount'].sum().mean()
        if pd.isna(avg_monthly_spending) or avg_monthly_spending == 0:
            avg_monthly_spending = expenses['amount'].sum()
        potential_leaks = summary[(summary['count'] >= 3) & (summary['mean_amount'] < (avg_monthly_spending * 0.1))]
        leaks = []
        for _, row in potential_leaks.iterrows():
            leaks.append({
                "description": row['description'],
                "frequency": row['count'],
                "annual_impact": round(row['total_sum'] * 12, 2),
                "message": f"تسرب محتمل: تنفق {row['total_sum']:.2f} على '{row['description']}' بشكل متكرر."
            })
        return leaks

    def calculate_advanced_credit_score(self) -> Dict:
        if self.df.empty: return {"score": 300, "level": "No Data", "reasons": ["لا توجد بيانات كافية"]}
        score = 500
        reasons = []
        savings_rate = self.get_savings_rate()
        if savings_rate > 20: score += 150; reasons.append("معدل ادخار ممتاز (>20%)")
        elif savings_rate > 10: score += 75; reasons.append("معدل ادخار جيد (>10%)")
        elif savings_rate < 0: score -= 100; reasons.append("تحذير: المصاريف تتجاوز الدخل")
        months_active = (self.df['date'].max() - self.df['date'].min()).days / 30
        if months_active >= 6: score += 100; reasons.append("سجل مالي مستقر لأكثر من 6 أشهر")
        anomalies = self.detect_anomalies()
        if not anomalies: score += 100; reasons.append("التزام تام بالميزانية")
        else: score -= len(anomalies) * 20; reasons.append(f"تم رصد {len(anomalies)} انحرافات")
        score = max(300, min(850, score))
        level = "ممتاز" if score >= 750 else "جيد جداً" if score >= 700 else "جيد" if score >= 650 else "مقبول" if score >= 600 else "ضعيف"
        return {"score": int(score), "level": level, "reasons": reasons}

    def simulate_scenario(self, impact_monthly: float, one_time_cost: float = 0, months: int = 12) -> Dict:
        if self.df.empty: return {"error": "No data"}
        income = self.df[self.df['type'] == 'income']['amount'].sum()
        expenses = self.df[self.df['type'] == 'expense']['amount'].sum()
        months_data = max(1, (self.df['date'].max() - self.df['date'].min()).days / 30)
        avg_monthly_net = (income - expenses) / months_data
        current_projection = avg_monthly_net * months
        scenario_projection = (avg_monthly_net + impact_monthly) * months - one_time_cost
        difference = scenario_projection - current_projection
        return {
            "current_expected_savings": round(current_projection, 2),
            "scenario_expected_savings": round(scenario_projection, 2),
            "net_impact": round(difference, 2),
            "verdict": "إيجابي" if difference > 0 else "سلبي",
            "message": f"هذا القرار سيؤدي إلى {'زيادة' if difference > 0 else 'نقص'} في مدخراتك بمقدار {abs(difference):.2f} خلال {months} شهر."
        }

    def simulate_goal_completion(self, target_amount: float, monthly_contribution: float) -> Dict:
        """محاكاة الوقت اللازم لتحقيق هدف مالي"""
        if monthly_contribution <= 0: return {"months": 999, "message": "المساهمة الشهرية يجب أن تكون أكبر من صفر."}
        months = target_amount / monthly_contribution
        return {
            "target_amount": target_amount,
            "monthly_contribution": monthly_contribution,
            "months_required": round(months, 1),
            "years_required": round(months / 12, 1)
        }

    def calculate_fire_readiness(self, annual_expenses: float = None) -> Dict:
        if self.df.empty and not annual_expenses: return {"error": "No data"}
        if not annual_expenses:
            expenses = self.df[self.df['type'] == 'expense']
            months_data = max(1, (self.df['date'].max() - self.df['date'].min()).days / 30)
            annual_expenses = (expenses['amount'].sum() / months_data) * 12
        fire_number = annual_expenses * 25
        self.df['net'] = self.df.apply(lambda x: x['amount'] if x['type'] == 'income' else -x['amount'], axis=1)
        current_net_worth = self.df['net'].sum()
        progress = (current_net_worth / fire_number) * 100 if fire_number > 0 else 0
        return {
            "annual_expenses": round(annual_expenses, 2),
            "fire_number": round(fire_number, 2),
            "current_net_worth": round(current_net_worth, 2),
            "progress_percentage": round(progress, 2),
            "remaining_to_fire": round(max(0, fire_number - current_net_worth), 2)
        }

    def calculate_survival_runway(self) -> Dict:
        if self.df.empty: return {"runway_days": 0, "status": "No Data"}
        expenses = self.df[self.df['type'] == 'expense']
        if expenses.empty: return {"runway_days": 999, "status": "No Expenses"}
        total_days = max(1, (self.df['date'].max() - self.df['date'].min()).days)
        avg_daily_expense = expenses['amount'].sum() / total_days
        self.df['net'] = self.df.apply(lambda x: x['amount'] if x['type'] == 'income' else -x['amount'], axis=1)
        current_balance = self.df['net'].sum()
        if avg_daily_expense <= 0: return {"runway_days": 999, "status": "Safe"}
        runway_days = current_balance / avg_daily_expense
        status = "آمن" if runway_days > 180 else "متوسط" if runway_days > 90 else "خطر"
        return {
            "runway_days": round(runway_days),
            "avg_daily_expense": round(avg_daily_expense, 2),
            "current_balance": round(current_balance, 2),
            "status": status
        }

    def analyze_asset_concentration(self, assets: List[Dict]) -> Dict:
        if not assets: return {"status": "No Assets", "concentration": {}, "vulnerabilities": []}
        df_assets = pd.DataFrame(assets)
        total_value = df_assets['value'].sum()
        if total_value == 0: return {"status": "Zero Value", "concentration": {}, "vulnerabilities": []}
        concentration = df_assets.groupby('asset_type')['value'].sum() / total_value * 100
        vulnerabilities = [f"تركيز عالٍ في {t} ({p:.1f}%)" for t, p in concentration.items() if p > 50]
        return {"concentration": concentration.to_dict(), "vulnerabilities": vulnerabilities, "risk_level": "High" if vulnerabilities else "Low"}

    def get_wealth_optimization_tips(self) -> List[str]:
        tips = []
        if self.df.empty: return tips
        runway = self.calculate_survival_runway()
        if runway['runway_days'] < 90: tips.append("الأولوية: بناء صندوق طوارئ يغطي 3 أشهر.")
        savings_rate = self.get_savings_rate()
        if savings_rate > 30: tips.append("معدل ادخار ممتاز! فكر في الاستثمار.")
        return tips

    def forecast_balance_advanced(self, days: int = 30) -> Dict:
        if self.df.empty: return {"forecast": [], "gaps": []}
        self.df['net'] = self.df.apply(lambda x: x['amount'] if x['type'] == 'income' else -x['amount'], axis=1)
        daily_net = self.df.groupby(self.df['date'].dt.date)['net'].sum()
        self.df['day_of_week'] = self.df['date'].dt.dayofweek
        dow_avg = self.df.groupby('day_of_week')['net'].mean()
        current_balance = daily_net.sum()
        forecast = []
        gaps = []
        last_date = self.df['date'].max()
        for i in range(1, days + 1):
            future_date = last_date + timedelta(days=i)
            daily_impact = dow_avg.get(future_date.weekday(), daily_net.mean())
            current_balance += daily_impact
            forecast.append({"date": future_date.strftime("%Y-%m-%d"), "estimated_balance": round(current_balance, 2)})
            if current_balance < 0: gaps.append({"date": future_date.strftime("%Y-%m-%d"), "deficit": abs(round(current_balance, 2))})
        return {"forecast": forecast, "gaps": gaps}

    def calculate_investment_performance(self, asset_history: List[Dict]) -> Dict:
        if not asset_history: return {"assets_performance": []}
        df_h = pd.DataFrame(asset_history)
        performance = []
        for asset_id, group in df_h.groupby('asset_id'):
            avg_price = group['price'].mean()
            performance.append({"asset_id": str(asset_id), "avg_purchase_price": round(avg_price, 2), "total_entries": len(group)})
        return {"assets_performance": performance}

    def calculate_purchasing_power_impact(self, inflation_rate: float = 0.05, years: int = 5) -> Dict:
        """حساب تأثير التضخم على القوة الشرائية للمدخرات الحالية"""
        if self.df.empty: return {"error": "No data"}
        self.df['net'] = self.df.apply(lambda x: x['amount'] if x['type'] == 'income' else -x['amount'], axis=1)
        current_balance = self.df['net'].sum()
        
        future_value = current_balance / ((1 + inflation_rate) ** years)
        loss = current_balance - future_value
        
        projections = {}
        for y in range(1, years + 1):
            projections[f"{y}_year"] = round(current_balance / ((1 + inflation_rate) ** y), 2)

        return {
            "current_balance": round(current_balance, 2),
            "inflation_rate": f"{inflation_rate*100}%",
            "years": years,
            "future_purchasing_power": round(future_value, 2),
            "loss_in_value": round(loss, 2),
            "projections": projections,
            "message": f"بعد {years} سنوات، ستعادل قيمة مدخراتك الحالية {future_value:.2f} فقط بسبب التضخم."
        }

    def forecast_balance(self, days: int = 30) -> Dict:
        """Alias for forecast_balance_advanced to maintain compatibility with older tests"""
        return self.forecast_balance_advanced(days)

    def get_spending_velocity(self) -> Dict:
        """حساب سرعة الصرف اليومية"""
        if self.df.empty: return {"velocity": 0}
        expenses = self.df[self.df['type'] == 'expense']
        if expenses.empty: return {"velocity": 0}
        total_days = max(1, (self.df['date'].max() - self.df['date'].min()).days)
        velocity = expenses['amount'].sum() / total_days
        return {"velocity": round(velocity, 2), "period_days": total_days}

    def analyze_portfolio_rebalancing(self, assets: List[Dict]) -> Dict:
        """تحليل الحاجة لإعادة توازن المحفظة الاستثمارية بناءً على النسب المستهدفة"""
        if not assets: return {"rebalance_needed": False, "actions": []}
        
        df_assets = pd.DataFrame(assets)
        total_value = df_assets['value'].sum()
        if total_value == 0: return {"rebalance_needed": False, "actions": []}
        
        df_assets['current_percentage'] = (df_assets['value'] / total_value) * 100
        
        actions = []
        rebalance_needed = False
        
        for _, asset in df_assets.iterrows():
            target = asset.get('target_percentage', 0)
            if target == 0: continue # Skip assets with no target
            
            current = asset['current_percentage']
            diff = current - target
            
            if abs(diff) > 5: # عتبة 5% لإعادة التوازن
                rebalance_needed = True
                action_type = "بيع" if diff > 0 else "شراء"
                amount = (abs(diff) / 100) * total_value
                actions.append({
                    "asset_name": asset['name'],
                    "current_p": round(current, 2),
                    "target_p": round(target, 2),
                    "action": action_type,
                    "estimated_amount": round(amount, 2)
                })
                
        return {
            "rebalance_needed": rebalance_needed,
            "total_portfolio_value": round(total_value, 2),
            "actions": actions
        }

    def get_smart_recommendations(self) -> List[str]:
        recommendations = []
        if self.df.empty: return recommendations
        savings_rate = self.get_savings_rate()
        if savings_rate < 10: recommendations.append("معدل ادخارك منخفض (أقل من 10%).")
        spending_by_cat = self.get_spending_by_category()
        if spending_by_cat:
            top_cat = max(spending_by_cat, key=spending_by_cat.get)
            recommendations.append(f"أعلى فئة صرف هي '{top_cat}'.")
        return recommendations

    def get_proactive_alerts(self) -> List[str]:
        alerts = []
        if self.df.empty: return alerts
        leaks = self.detect_money_leaks()
        for leak in leaks[:2]: alerts.append(leak['message'])
        runway = self.calculate_survival_runway()
        if runway['runway_days'] < 30: alerts.append("تحذير: رصيدك يغطي أقل من 30 يوماً.")
        return alerts
