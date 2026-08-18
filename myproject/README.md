# myproject

ממשק Gradio שממירה טקסט טבעי לפקודת Windows CMD.

## התקנה

1. וודא שיש לך את `Python 3.8+`.
2. התקן תלויות:
   ```powershell
   pip install -e .
   ```
3. צור קובץ `.env` עם המפתח שלך מ-[Google Cloud Console](https://console.cloud.google.com/):
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

## הפעלה

```powershell
python main.py
```

## שימוש

1. פתח את הקישור ש-Gradio מציג בדפדפן.
2. כתוב בקצרה מה אתה רוצה לעשות.
3. לחץ `הצג פקודה` כדי לראות את הפקודה המוצעת.
4. אם נכון, לחץ `הרץ פקודה` כדי להפעיל את הפקודה.

## הערות

- המערכת מבצעת בדיקת תקינות בסיסית לפני הרצת הפקודה.
- הפקודות מאפשרות רק פעולות Windows CMD פשוטות.
- אם יש לך `GOOGLE_API_KEY`, המערכת תנסה להשתמש ב-Google Generative AI כדי ליצור פקודות.
- ההוראות למודל ה-LLM נמצאות בקובץ `system_prompt.md`.
