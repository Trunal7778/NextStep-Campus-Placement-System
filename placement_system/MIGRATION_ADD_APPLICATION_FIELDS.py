"""
Database Migration Script - Add Application Additional Fields and Job Type
==========================================================================

This script adds the following columns to the 'application' table:
- linkedin_profile (String 255) - LinkedIn profile URL
- portfolio_url (String 255) - Portfolio or personal website
- cover_letter (Text) - Cover letter/motivation
- expected_salary (String 100) - Expected salary range
- availability_date (Date) - When can start
- additional_notes (Text) - Any additional information

And adds the following column to the 'job' table:
- job_type (String 50, default 'Full-time') - Job type (Full-time, Internship, Part-time, Contract)

USAGE:
------
Run this migration after updating the Application and Job models.

METHOD 1: Using Flask-Migrate (Recommended)
-------------------------------------------
flask db migrate -m "Add additional fields to application and job tables"
flask db upgrade

METHOD 2: Manual SQL (if Flask-Migrate not initialized)
-------------------------------------------------------
Use the SQL commands below based on your database:

For SQLite:
-----------
ALTER TABLE application ADD COLUMN linkedin_profile VARCHAR(255);
ALTER TABLE application ADD COLUMN portfolio_url VARCHAR(255);
ALTER TABLE application ADD COLUMN cover_letter TEXT;
ALTER TABLE application ADD COLUMN expected_salary VARCHAR(100);
ALTER TABLE application ADD COLUMN availability_date DATE;
ALTER TABLE application ADD COLUMN additional_notes TEXT;
ALTER TABLE job ADD COLUMN job_type VARCHAR(50) DEFAULT 'Full-time';

For PostgreSQL:
--------------
ALTER TABLE application ADD COLUMN linkedin_profile VARCHAR(255);
ALTER TABLE application ADD COLUMN portfolio_url VARCHAR(255);
ALTER TABLE application ADD COLUMN cover_letter TEXT;
ALTER TABLE application ADD COLUMN expected_salary VARCHAR(100);
ALTER TABLE application ADD COLUMN availability_date DATE;
ALTER TABLE application ADD COLUMN additional_notes TEXT;
ALTER TABLE job ADD COLUMN job_type VARCHAR(50) DEFAULT 'Full-time';

For MySQL:
----------
ALTER TABLE application ADD COLUMN linkedin_profile VARCHAR(255);
ALTER TABLE application ADD COLUMN portfolio_url VARCHAR(255);
ALTER TABLE application ADD COLUMN cover_letter TEXT;
ALTER TABLE application ADD COLUMN expected_salary VARCHAR(100);
ALTER TABLE application ADD COLUMN availability_date DATE;
ALTER TABLE application ADD COLUMN additional_notes TEXT;
ALTER TABLE job ADD COLUMN job_type VARCHAR(50) DEFAULT 'Full-time';

ROLLBACK (if needed):
--------------------
ALTER TABLE application DROP COLUMN linkedin_profile;
ALTER TABLE application DROP COLUMN portfolio_url;
ALTER TABLE application DROP COLUMN cover_letter;
ALTER TABLE application DROP COLUMN expected_salary;
ALTER TABLE application DROP COLUMN availability_date;
ALTER TABLE application DROP COLUMN additional_notes;
ALTER TABLE job DROP COLUMN job_type;
"""

# If running this as a Python script with Flask app context:
if __name__ == '__main__':
    print(__doc__)
    print("\nNOTE: This is a documentation file.")
    print("Please run the commands manually or use Flask-Migrate as described above.")
