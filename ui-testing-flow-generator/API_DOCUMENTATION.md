# UI Testing Flow Generator - תיעוד API

## סקירה כללית
מערכת לסריקה אוטומטית של אתרים ויצירת בדיקות UI באופן אוטומטי.

## API Endpoints

### 1. סריקת אתר חברה
```http
POST /api/v1/companies/{company_id}/crawl?start_url={url}
```

**תיאור**: סורק אתר באופן רקורסיבי ובונה גרף של אלמנטי UI

**פרמטרים**:
- `company_id` (string): מזהה ייחודי לחברה
- `start_url` (query param): כתובת האתר לסריקה

**דוגמה**:
```bash
curl -X POST "http://localhost:8001/api/v1/companies/mycompany/crawl?start_url=https://example.com"
```

**תשובה**:
```json
{
  "message": "Crawling started for mycompany",
  "company_id": "mycompany", 
  "start_url": "https://example.com",
  "status": "in_progress"
}
```

### 2. קבלת גרף UI של חברה
```http
GET /api/v1/companies/{company_id}/graph
```

**תיאור**: מחזיר את הגרף המלא שנבנה עבור החברה

**תשובה**:
```json
{
  "company_id": "mycompany",
  "nodes": {
    "node_id_1": {
      "id": "node_id_1",
      "step_name": "Click Login Button",
      "element_type": "button",
      "interaction_type": "click",
      "selector": {
        "primary": "[data-testid='login-btn']",
        "fallbacks": ["button:has-text('Login')"]
      }
    }
  },
  "edges": [...],
  "created_at": "2025-09-10T...",
  "updated_at": "2025-09-10T..."
}
```

### 3. יצירת בדיקה מהוראה
```http
POST /api/v1/companies/{company_id}/test
```

**Body**:
```json
{
  "instruction": "בדוק הצעת הלוואה עבור 2 ילדים",
  "company_id": "mycompany"
}
```

**תשובה**:
```json
{
  "instruction": "בדוק הצעת הלוואה עבור 2 ילדים",
  "company_id": "mycompany",
  "relevant_nodes_count": 5,
  "playwright_code": "// Generated test code...",
  "generated_at": "2025-09-10T..."
}
```

### 4. רשימת חברות
```http
GET /api/v1/companies
```

### 5. סטטיסטיקות גרף
```http
GET /api/v1/companies/{company_id}/stats
```

### 6. מחיקת גרף חברה
```http
DELETE /api/v1/companies/{company_id}/graph
```

## דוגמאות שימוש

### זרימת עבודה בסיסית:

1. **סרוק אתר**:
```bash
curl -X POST "http://localhost:8001/api/v1/companies/tenant1/crawl?start_url=https://myapp.com"
```

2. **בדוק מה נמצא**:
```bash
curl "http://localhost:8001/api/v1/companies/tenant1/stats"
```

3. **צור בדיקה**:
```bash
curl -X POST "http://localhost:8001/api/v1/companies/tenant1/test" \
  -H "Content-Type: application/json" \
  -d '{"instruction": "test login flow", "company_id": "tenant1"}'
```

## מבנה הגרף

הגרף מכיל:
- **Nodes**: אלמנטי UI (כפתורים, שדות, קישורים)
- **Edges**: זרימה בין אלמנטים  
- **Selectors**: מספר אסטרטגיות לזיהוי אלמנטים
- **Representative Values**: ערכים לבדיקת שדות מספרים

## סוגי אלמנטים נתמכים

- `button` - כפתורים
- `input` - שדות קלט
- `number_input` - שדות מספרים
- `select` - רשימות נפתחות
- `checkbox` - תיבות סימון
- `link` - קישורים
- `chat_input` - כניסת צ'אט

## קודי שגיאה

- `404` - גרף לא נמצא
- `500` - שגיאה בסריקה
- `200` - הצלחה

## הערות טכניות

- הסריקה מתבצעת ברקע (background task)
- עומק מקסימלי: 3 רמות
- מגבלת אלמנטים: 20 לעמוד
- זמן קצוב: 30 שניות לעמוד
