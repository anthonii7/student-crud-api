# Student CRUD API

Module 5 exercise: all six CRUD endpoints for a student, saved in SQLite with SQLAlchemy.

```
student-crud-api/
├── app/
│   ├── main.py          ← creates the tables and the app
│   ├── database.py      ← engine, SessionLocal, Base, get_db()
│   ├── models/
│   │   └── student.py   ← Student table (email is unique)
│   ├── schemas/
│   │   └── student.py   ← StudentCreate, StudentUpdate, StudentPatch, StudentResponse
│   └── routers/
│       └── students.py  ← the 6 endpoints
└── requirements.txt
```

## Run it

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs.

| Method | Path | Does | Success |
|---|---|---|---|
| POST | `/students` | Create a student, 409 if the email is taken | 201 |
| GET | `/students` | List, filter with `?major=` and `?min_gpa=` | 200 |
| GET | `/students/{id}` | One student, or 404 | 200 |
| PUT | `/students/{id}` | Replace everything (name + email required) | 200 |
| PATCH | `/students/{id}` | Change only the fields you send | 200 |
| DELETE | `/students/{id}` | Delete, returns a message | 200 |

`gpa` has to be between 0.0 and 4.0 or you get a 422.

PUT vs PATCH: if you PUT without `major`, the major gets cleared. If you PATCH without `major`, it stays the same.
