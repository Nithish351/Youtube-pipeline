"""
Create Airflow admin user
"""

import os
import sys

# Set Airflow home if not set
if "AIRFLOW_HOME" not in os.environ:
    os.environ["AIRFLOW_HOME"] = os.path.expanduser("~/airflow")

from airflow import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
try:
    from airflow.api_fastapi.common.db.models import User
except ImportError:
    try:
        from airflow.security.models import User
    except ImportError:
        # Try the legacy location
        from airflow.models.user import User

def create_admin_user():
    """Create an admin user for Airflow"""
    try:
        session = settings.Session()
        
        # Check if user already exists
        user = session.query(User).filter(User.username == "admin").first()
        
        if user:
            print("Admin user already exists. Updating...")
            user.email = "admin@example.com"
            user.firstname = "user"
            user.lastname = "admin"
            user.set_password("admin")
        else:
            print("Creating new admin user...")
            user = User(
                username="admin",
                email="admin@example.com",
                firstname="user",
                lastname="admin",
                is_active=True,
            )
            user.set_password("admin")
            session.add(user)
        
        # Mark as superuser and admin
        user.is_superuser = True
        
        session.commit()
        session.close()
        
        print("✓ Admin user created/updated successfully")
        print("  Username: admin")
        print("  Password: admin")
        print("  Email: admin@example.com")
        return True
    except Exception as e:
        print(f"✗ Error creating admin user: {str(e)}")
        return False

if __name__ == "__main__":
    create_admin_user()
