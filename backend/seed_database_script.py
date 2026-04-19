#!/usr/bin/env python
import sys
from app import app, seed_database

if __name__ == '__main__':
    with app.app_context():
        seed_database()
        print('✅ Database seeded successfully!')
