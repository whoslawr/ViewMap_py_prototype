from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['cybersec_db']

# creare referinte la colectii (tabels)
users = db['users']
clients = db['clients']
cameras = db['cameras']
camera_logs = db['camera_logs']
user_login_logs = db['user_login_logs']