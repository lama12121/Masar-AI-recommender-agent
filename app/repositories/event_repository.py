class EventRepository:

    def __init__(self, db):
        self.db = db

    def get_events_by_ids(self, ids):
        return self.db.query(Event).filter(Event.id.in_(ids)).all()
