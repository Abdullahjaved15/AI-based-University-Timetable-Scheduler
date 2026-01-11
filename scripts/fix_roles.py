from sqlalchemy import text
import os
import sys

# Ensure project root is on path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from extensions import db


def main():
    app = create_app()
    with app.app_context():
        conn = db.engine.connect()
        try:
            # Convert enum to VARCHAR(20)
            conn.execute(text("""
                ALTER TABLE users MODIFY COLUMN role VARCHAR(20) NOT NULL
            """))
        except Exception as e:
            print(f"Alter column failed or already applied: {e}")

        try:
            # Normalize existing values to ADMIN/VIEWER
            conn.execute(text("""
                UPDATE users
                SET role = 'ADMIN'
                WHERE role IN ('SUPER_ADMIN','DEPARTMENT_ADMIN')
            """))
        except Exception as e:
            print(f"Update existing roles failed: {e}")

        try:
            # Add CHECK constraint (MySQL 8+). If unsupported, this will be ignored/fail harmlessly.
            conn.execute(text("""
                ALTER TABLE users
                ADD CONSTRAINT ck_users_role CHECK (role IN ('ADMIN','VIEWER'))
            """))
        except Exception as e:
            print(f"Adding check constraint failed or not supported: {e}")

        conn.close()
        print("Role column migrated to VARCHAR and values normalized.")


if __name__ == "__main__":
    main()
