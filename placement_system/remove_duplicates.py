"""Remove duplicate contact messages"""
from app import create_app
from app.models import db, ContactMessage

app = create_app()

with app.app_context():
    # Find all messages from dk1122@gmail.com
    messages = ContactMessage.query.filter_by(email='dk1122@gmail.com').order_by(ContactMessage.id).all()
    
    print(f"Found {len(messages)} messages from dk1122@gmail.com:")
    for msg in messages:
        print(f"  ID: {msg.id}, Name: {msg.name}, Created: {msg.created_at}")
    
    if len(messages) > 1:
        # Keep the first one, delete the rest
        keep_msg = messages[0]
        delete_msgs = messages[1:]
        
        print(f"\nKeeping message ID: {keep_msg.id}")
        print(f"Deleting {len(delete_msgs)} duplicate(s):")
        
        for msg in delete_msgs:
            print(f"  Deleting ID: {msg.id}")
            db.session.delete(msg)
        
        db.session.commit()
        print("\n✅ Duplicates removed successfully!")
    else:
        print("\nNo duplicates found.")
