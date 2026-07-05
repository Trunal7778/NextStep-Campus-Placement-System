# Quick Reference: Table Name Changes

## 🎯 Quick Command Reference

### Before Migration

```bash
# 1. Backup database
cp instance/placement_system.db instance/placement_system.db.backup

# 2. Check current tables
python migrate_table_names.py check
```

### Run Migration

```bash
# Run the migration script
python migrate_table_names.py
```

### After Migration

```bash
# 1. Verify changes
python verify_table_renames.py

# 2. Test application
python run.py
```

## 📊 Table Name Mapping

| Old Name | New Name | Status |
|----------|----------|--------|
| `student_profile` | `student_info` | ✅ Updated |
| `company_profile` | `companies_info` | ✅ Updated |
| `job` | `job_info` | ✅ Updated |
| `application` | `application_info` | ✅ Updated |
| `contact_message` | `faq_info` | ✅ Updated |
| `skill_quiz_question` | `quizzes_info` | ✅ Updated |
| `skill_quiz_attempt` | `quizzes_info_attempt` | ✅ Updated |

## 🔧 What Changed

### Model Files (Python Code)
- ✅ All `__tablename__` attributes updated
- ✅ All `db.ForeignKey()` references updated
- ✅ No changes to model class names
- ✅ No changes to relationships
- ✅ No syntax errors

### Database (SQL)
- 🔄 Need to run `migrate_table_names.py` to rename tables
- 🔄 All data will be preserved
- 🔄 All indexes and constraints preserved

## ⚡ One-Line Commands

```bash
# Complete migration in 3 commands:
cp instance/placement_system.db instance/placement_system.db.backup && \
python migrate_table_names.py && \
python verify_table_renames.py
```

## 🚨 If Something Goes Wrong

```bash
# Restore backup
cp instance/placement_system.db.backup instance/placement_system.db

# Check git status
git status

# Revert code changes (if needed)
git checkout app/models/
```

## ✅ Success Indicators

After migration, you should see:
- ✅ `verify_table_renames.py` shows all checks passing
- ✅ Application starts without errors
- ✅ All routes accessible
- ✅ Database operations work correctly
- ✅ No foreign key constraint errors

## 📞 Common Issues

### Issue: "Table already exists"
**Solution:** Migration was already run. Check with `migrate_table_names.py check`

### Issue: "Table not found"
**Solution:** Old tables don't exist. Either fresh DB or already migrated.

### Issue: Foreign key errors
**Solution:** Make sure you ran the migration script. The model files are updated but the database tables need to be renamed.

## 📝 Files Created

1. **migrate_table_names.py** - Main migration script
2. **verify_table_renames.py** - Verification script
3. **TABLE_RENAME_MIGRATION.md** - Full documentation
4. **QUICK_REFERENCE_TABLE_RENAME.md** - This file

## 🎯 Next Steps

1. ✅ Code changes complete
2. 🔄 Run migration script
3. 🔄 Verify with verification script
4. 🔄 Test application thoroughly
5. 🔄 Commit changes to git

---

**Need help?** Check [TABLE_RENAME_MIGRATION.md](TABLE_RENAME_MIGRATION.md) for detailed documentation.
