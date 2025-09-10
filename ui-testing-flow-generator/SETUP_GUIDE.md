# UI Testing Flow Generator - מערכת ליצירת בדיקות UI אוטומטיות

## התקנה והרצה

### שלב 1: התקנת דרישות
```bash
pip install -r requirements.txt
```

### שלב 2: התקנת Playwright (אופציונלי - לפונקציונליות מלאה)
```bash
playwright install
```

### שלב 3: הרצת השרת
באחת מהדרכים הבאות:

**אופציה 1: הרצה ישירה**
```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

**אופציה 2: הרצה דרך הקובץ הראשי**
```bash
python src/main.py
```

**אופציה 3: הרצה דרך קובץ BAT (Windows)**
```bash
run_server.bat
```

## גישה לשרת

לאחר הרצת השרת, המערכת זמינה בכתובות:

- **ממשק ראשי**: http://localhost:8000
- **בדיקת בריאות**: http://localhost:8000/health  
- **תיעוד API**: http://localhost:8000/docs
- **תיעוד ReDoc**: http://localhost:8000/redoc

## API Endpoints זמינים

### ניהול חברות וגרפים
- `GET /api/v1/companies` - רשימת כל החברות
- `GET /api/v1/companies/{company_id}/graph` - קבלת גרף UI של חברה
- `GET /api/v1/companies/{company_id}/stats` - סטטיסטיקות גרף
- `DELETE /api/v1/companies/{company_id}/graph` - מחיקת גרף חברה

### יצירת בדיקות (בפיתוח)
- `POST /api/v1/companies/{company_id}/crawl` - סריקת אתר חברה  
- `POST /api/v1/companies/{company_id}/test` - יצירת בדיקה מהוראה

## דוגמאות שימוש

### בדיקת בריאות המערכת
```bash
curl http://localhost:8000/health
```

### קבלת רשימת חברות
```bash
curl http://localhost:8000/api/v1/companies
```

### יצירת בדיקה מהוראה (דוגמה)
```bash
curl -X POST "http://localhost:8000/api/v1/companies/test_company/test" \
  -H "Content-Type: application/json" \
  -d '{
    "instruction": "בדוק הצעת הלוואה עבור 2 ילדים",
    "company_id": "test_company"
  }'
```

## מבנה הפרויקט

```
src/
├── main.py                     # נקודת כניסה ראשית
├── api/
│   ├── models/
│   │   └── graph_models.py     # מודלי נתונים
│   └── routes/
│       └── graph.py           # נתיבי API
├── services/
│   ├── ui_mapper.py           # ניהול גרפי UI
│   └── self_healing.py        # תיקון אוטומטי של בדיקות
└── core/
    └── config.py              # הגדרות מערכת

data/
└── companies/                 # גרפי UI של חברות

logs/                         # יומני מערכת
```

## הערות חשובות

1. **Playwright**: עבור הפונקציונליות המלאה של סריקת אתרים, יש להתקין Playwright
2. **נתונים**: גרפי ה-UI נשמרים בתיקיית `data/companies`
3. **לוגים**: יומני המערכת נשמרים בתיקיית `logs`

## פתרון בעיות נפוצות

### השרת לא עולה
- ודא שהמודולים הנדרשים מותקנים: `pip install -r requirements.txt`
- בדוק שהפורט 8000 פנוי

### שגיאות Playwright
- התקן Playwright browsers: `playwright install`
- ודא שהמערכת תומכת בדפדפני Playwright

### בעיות עם נתיבים
- ודא שהתיקיות `data/companies` ו-`logs` קיימות
- הרץ את השרת מתוך תיקיית הפרויקט הראשית

## פיתוח נוסף

המערכת מוכנה לפיתוח נוסף של:
- סריקה אוטומטית של אתרים
- יצירת קוד Playwright
- בינה מלאכותית לזיהוי אלמנטים
- תיקון אוטומטי של בדיקות
