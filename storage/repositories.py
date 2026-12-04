from storage.database import Database
class Repository:
    def __init__(self,path): self.db=Database(path)
    def messages(self): return self.db.list_messages()
