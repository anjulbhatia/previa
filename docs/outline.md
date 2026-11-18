ML Pipeline:
Use Python FastAPI, SkLearn etc.

Web: 
Simple Node(Hono) based with HTMX Use Tailwind v4
/ -> Index page. Explainer for the Project for a reviewer. Include a navigation, hero section, features section, methodology. Make moble responsive.
/t/[id]: page for the specific case tracking.
/admin - for admin to manipulate over the database.
/u/[user], /u/[user]/history, /u/[user]/evaluation, /u/[user]/cases - for user specific
/p/, /p/cases - for practinioner to review his charts and his users associated to him.

Dashboard: 
Use Streamlit
ideal way to display all at once. To build a s a ML Data App which is used for testing of ML model and quick evaluation.

API:
use FastAPI.
to serve the ML model + to CRUD the DB.

MCP:
use FastMCP, Python to build one. 
to serve the ML model + to CRUD the DB.

DB: Use Local SQLite with Pydantic and Drizzle for ORM.
