# توثيق مشروع المحاسب الشخصي الذكي - الإصدار 2.0

## مقدمة

تم تطوير مشروع المحاسب الشخصي الذكي (Smart Personal Finance Manager) لإضافة مجموعة من الميزات والوظائف المتقدمة التي تهدف إلى تحسين تجربة المستخدم وتوفير تحليلات مالية أعمق وأكثر ذكاءً. يركز هذا التوثيق على التغييرات الرئيسية التي تم إجراؤها والميزات الجديدة التي تم دمجها في النظام.

## الميزات الجديدة والتحسينات

### 1. نظام المحافظ المتعددة (Multi-Wallet Support)

تمت إضافة دعم للمحافظ المتعددة، مما يسمح للمستخدم بإدارة أمواله عبر مصادر مختلفة مثل المحافظ النقدية، الحسابات البنكية، بطاقات الائتمان، والمحافظ الرقمية. يمكن الآن تسجيل المعاملات وربطها بمحفظة محددة، بالإضافة إلى إمكانية التحويل بين المحافظ مع مراعاة فروقات العملات.

- **الملفات المتأثرة**: `core/models.py`, `data/database.py`, `services/finance_service.py`, `main.py`
- **التغييرات الرئيسية**:
    - إضافة فئة `Wallet` و `WalletType` في `core/models.py`.
    - تحديث `database.py` لإنشاء جدول `wallets` وتعديل جدول `transactions` ليشمل `wallet_id`.
    - إضافة وظائف `create_wallet` و `transfer_between_wallets` في `FinanceService`.
    - إضافة نقاط نهاية API جديدة في `main.py` لإدارة المحافظ والتحويل بينها.

### 2. محرك النصائح الذكي المتقدم (Advanced AI Insights)

تم تعزيز محرك التحليلات لتقديم نصائح مالية أكثر دقة وذكاءً بناءً على أنماط الإنفاق التاريخية للمستخدم. تشمل التحسينات اكتشاف الاشتراكات المتكررة وتحديد أيام الذروة في الإنفاق.

- **الملفات المتأثرة**: `analytics/engine.py`, `main.py`
- **التغييرات الرئيسية**:
    - إضافة وظائف `detect_subscriptions` و `get_peak_spending_days` في `AnalyticsEngine`.
    - تحديث `get_smart_recommendations` لدمج هذه التحليلات الجديدة.
    - إضافة نقطة نهاية API جديدة `/analytics/subscriptions` في `main.py`.

### 3. نظام الميزانية المرن (Flexible Budgeting)

تم تطوير نظام الميزانية لدعم فترات زمنية مختلفة (أسبوعية، شهرية، سنوية) وإضافة ميزة ترحيل الفائض (Rollover) للشهر التالي، مما يوفر مرونة أكبر في إدارة الميزانيات.

- **الملفات المتأثرة**: `core/models.py`, `data/database.py`, `services/finance_service.py`, `main.py`
- **التغييرات الرئيسية**:
    - إضافة فئة `BudgetPeriod` في `core/models.py`.
    - تعديل نموذج `Budget` ليشمل `period_type` و `period_value` و `rollover_amount`.
    - تحديث `database.py` لتعديل جدول `budgets` ليتوافق مع النموذج الجديد.
    - تعديل وظائف `set_budget` و `_check_budget_alerts` في `FinanceService` لدعم الفترات المختلفة وترحيل الفائض.
    - تحديث نقطة نهاية API `/budgets` في `main.py`.

### 4. تحسين إدارة الديون (Enhanced Debt Management)

تم تحسين نظام إدارة الديون لتتبع أفضل للديون والالتزامات، بما في ذلك القدرة على تسجيل دفعات الديون وتحديث المبلغ المتبقي، بالإضافة إلى دعم معدلات الفائدة.

- **الملفات المتأثرة**: `core/models.py`, `data/database.py`, `services/finance_service.py`, `main.py`
- **التغييرات الرئيسية**:
    - تعديل نموذج `Debt` ليشمل `remaining_amount` و `interest_rate`.
    - تحديث `database.py` لتعديل جدول `debts`.
    - إضافة وظيفة `pay_debt` في `FinanceService` لتسجيل دفعات الديون.
    - إضافة نقطة نهاية API جديدة `/debts/{debt_id}/pay` في `main.py`.

## كيفية التشغيل والتجربة

للتشغيل والتجربة، اتبع الخطوات التالية:

1.  **تثبيت التبعيات**:
    ```bash
    pip install -r requirements.txt
    pip install python-dotenv cryptography fpdf pandas openpyxl
    ```

2.  **إعداد البيئة**:
    قم بتعديل ملف `.env` وإضافة مفتاح التشفير الخاص بك. مثال:
    ```
    SECRET_KEY=your_super_secret_key_here
    ```

3.  **تشغيل التطبيق**:
    ```bash
    python main.py
    ```
    أو باستخدام uvicorn:
    ```bash
    uvicorn main:app --reload
    ```

4.  **الوصول إلى التوثيق**:
    افتح المتصفح على `http://localhost:8000/docs` لرؤية توثيق Swagger التفاعلي.

5.  **تشغيل ملف الاختبار (اختياري)**:
    يمكنك تشغيل ملف `test_new_features.py` الذي تم إنشاؤه للتحقق من عمل الميزات الجديدة:
    ```bash
    export PYTHONPATH=$PYTHONPATH:/home/ubuntu/smart_finance_manager && python3 /home/ubuntu/smart_finance_manager/smart_finance_manager/test_new_features.py
    ```

## الخاتمة

تهدف هذه التحسينات إلى جعل المحاسب الشخصي الذكي أداة أكثر شمولاً وفعالية في إدارة الشؤون المالية الشخصية، مع التركيز على المرونة والتحليلات الذكية. نأمل أن تساهم هذه الميزات في تمكين المستخدمين من اتخاذ قرارات مالية أفضل وتحقيق أهدافهم.
