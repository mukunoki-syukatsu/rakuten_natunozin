# README

## Step0. You may want to know before start

### Framework

This project uses **PostgreSQL** as the DB (local) while the backend is developed using the **FastAPI + Streamlit** as framework on **Python3.12.4**. 

### File Structure

The `DB/` DIR contains the basic schema designs, the dummy data for seeding the tables and an `item.csv` stored real-world item name, category and its link in Rakuten Ichiba.

The `backend/` DIR contains:

- `api/`, all APIs we developed are here. New API code should also be planted here.
- `core/`, setting files about environment file and database.
- `.env.example`, **please rename it to** `.env` **before starting!**
  - This file stored the secret key for hashing user pw.
  - Generally people use a better way to share the key and we should never push `.env` to git, but this time lets just use this one.
- Other code files.

Other files under `/` is about front end design.

## Step1. Some settings before running backend

### Initialize your local DB

This demo uses local DB. Please make sure you have install newest **PostgreSQL** in your machine and able to access it either via GUI tools (e.g. pgAdmin) or CLI. Personally I advice you to create a new user for accessing the DB, manually give privilege to it via query:

```sql
-- Assume I create user: team8-api
-- My database is disaster4B_demo

GRANT USAGE ON SCHEMA public TO "team8-api";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "team8-api";
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO "team8-api";
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "team8-api";
ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT USAGE, SELECT ON SEQUENCES TO "team8-api";
```

Then we can run the `.sql` code in `DB/` by sequence : `SchemaDesign.sql` -> `seeding*.sql`.

Finally, please change the database setting before running test, which is in `backend/core/db.py`. **The following sample is mine, please modify it to adapt your own DB!**

```python
# WE USE LOCAL THIS TIME (yixin's sample)
# "postgresql://<username>:<pw>@<localhost>:<port>/<databasename>"
DATABASE_URL = "postgresql://team8-api:team8@localhost:1145/disaster4B_demo"
```

I know its not a cool way to connect database but just edit that line for this time.

### Initialize your Python venv

Create a venv in the project DIR at first. In this step I do:

```
python -m venv venv
.\venv\Scripts\activate
```

And always make sure the venv is on, if not, redo  `.\venv\Scripts\activate`.

### Install the libs

This project depends libs including:

```
pip install fastapi "uvicorn[standard]"
pip install sqlalchemy asyncpg
pip install "python-jose[cryptography]" "passlib[bcrypt]"
pip install pydantic-settings
```

... or more, install whatever you asked by the error report.

## Step2. Run the backend and test them

Active the uvicorn server 

```
uvicorn main:app --reload --port 8000
```

and them you can check all APIs at http://127.0.0.1:8000/docs. BTW if your frontend(streamlit) also occupy this port, you'd better change the port param.

**Warning: please register shelter user via FASTAPI doc page, since we don't have register page this time.** However we do have the API `POST /users/regiter`. My demo use `user=shelter1,pw=1,shelter_id=1` for the first shelter, repeat that until 8.

## Step3. Run the frontend

Please make sure the uvicorn working on port 8000 `--port 8000` for this demo. Then run the front end with another terminal (make sure venv is enabled):

```python
streamlit run app.py
```
