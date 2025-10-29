# Files to Delete Manually

## Backend Files (Old/Unused)
1. `backend/main.py` - Old FastAPI main file (replaced by sqlite_main.py and postgresql_main.py)
2. `backend/test_server.py` - Test server file (no longer needed)
3. `backend/create_tables.py` - Old table creation script (replaced by postgresql_setup.sql)
4. `backend/app/` - Entire directory (old structure, not used anymore)
   - `backend/app/core/config.py`
   - `backend/app/services/ai_planner.py`
   - `backend/app/main.py`
   - All other files in the app directory

## Configuration Files (Optional to keep)
- `backend/.env` - Keep if you want to store environment variables
- `backend/create_tables.sql` - Old SQL file (replaced by postgresql_setup.sql)

## Keep These Important Files:
- `backend/sqlite_main.py` - Current SQLite implementation
- `backend/postgresql_main.py` - New PostgreSQL implementation  
- `backend/postgresql_setup.sql` - PostgreSQL database setup
- `backend/sqlite_gui.py` - SQLite database GUI
- All frontend files in `frontend/src/`

## Summary:
**DELETE**: backend/main.py, backend/test_server.py, backend/create_tables.py, entire backend/app/ directory
**KEEP**: sqlite_main.py, postgresql_main.py, postgresql_setup.sql, sqlite_gui.py, all frontend files
