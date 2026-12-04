import json
from pathlib import Path
from storage.database import Database

class StateManager:
    def __init__(self, db_path): self.db=Database(db_path)
    def load(self): return self.db.load_state()
    def save(self,state): self.db.save_state(state)
    def add_message(self,message,extraction):
        self.db.add_message(message,extraction.model_dump())
