@echo on
echo ================================
echo 🔹 تهيئة بيئة عمل للتعرف على الوجوه
echo ================================

:: اطلب من المستخدم إدخال اسم البيئة
set /p vname="ادخل اسم البيئة: "

:: إنشاء بيئة افتراضية جديدة
python -m venv %vname%

:: تفعيل البيئة
call %vname%\Scripts\activate

:: تحديث pip
python -m pip install --upgrade pip

:: تثبيت المكتبات المطلوبة
echo 🔹 تثبيت المكتبات من requirements.txt ...
pip install -r requirements.txt

echo ================================
echo ✅ البيئة %vname% جاهزة للاستخدام.
echo لتفعيلها لاحقاً اكتب:
echo call %vname%\Scripts\activate
echo ================================
pause
