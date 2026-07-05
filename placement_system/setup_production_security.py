"""
Quick Setup Script for Production Security Features
Run this after pulling the latest code
"""
import sys
import os

print("="*60)
print("🔒 PRODUCTION SECURITY SETUP")
print("="*60)
print()

# Step 1: Check Python version
print("1. Checking Python version...")
if sys.version_info < (3, 8):
    print("   ❌ Python 3.8+ required")
    sys.exit(1)
print("   ✓ Python version OK")

# Step 2: Check if in correct directory
print("\n2. Checking directory...")
if not os.path.exists('app') or not os.path.exists('run.py'):
    print("   ❌ Please run from project root directory")
    sys.exit(1)
print("   ✓ Directory OK")

# Step 3: Run database migration
print("\n3. Running database migration...")
try:
    exec(open('migrate_production_security.py', encoding='utf-8').read())
    print("   ✓ Migration completed")
except Exception as e:
    print(f"   ❌ Migration failed: {e}")
    print("   Please fix errors and try again")
    sys.exit(1)

# Step 4: Check Redis (optional)
print("\n4. Checking Redis...")
try:
    import redis
    r = redis.Redis(host='localhost', port=6379)
    r.ping()
    print("   ✓ Redis connected (production rate limiting enabled)")
except:
    print("   ⚠️  Redis not available (using in-memory fallback)")
    print("      For production, install Redis: pip install redis")

# Step 5: Summary
print("\n" + "="*60)
print("✅ SETUP COMPLETE!")
print("="*60)
print()
print("Production security features enabled:")
print("  • Session timeout: 12 hours (idle: 30 min)")
print("  • Account lockout: 5 failed attempts → 15 min lock")
print("  • Password policy: 8+ chars, mixed case, numbers, special chars")
print("  • Rate limiting: Redis-based (or in-memory fallback)")
print("  • Forced password change: Admin on first login")
print()
print("⚠️  IMPORTANT:")
print("  1. Admin must change password on first login")
print("  2. Check PRODUCTION_UPGRADES.md for full documentation")
print("  3. Test all features before deploying to production")
print()
print("Start the application with: python run.py")
print("="*60)
