from decouple import config

print("DEBUG DB_ENGINE:", config("DB_ENGINE", default="NOT FOUND"))
