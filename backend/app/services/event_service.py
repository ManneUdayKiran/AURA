from typing import Optional, List
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING, ASCENDING
from bson import ObjectId
import logging

from app.models.calendar import EventInDB, EventCreate, EventUpdate, EventType, EventPriority

logger = logging.getLogger(__name__)

def convert_objectid_to_string(doc):
    """Convert MongoDB ObjectId fields to strings for Pydantic models"""
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
        doc["id"] = doc["_id"]
    return doc

class EventService:
    def __init__(self, database):
        self.database = database
        self.collection = database.calendar_events
    
    async def create_event(self, event_data: EventCreate, user_id: str) -> EventInDB:
        """Create a new calendar event"""
        event_doc = {
            **event_data.dict(),
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        result = await self.collection.insert_one(event_doc)
        event_doc["_id"] = result.inserted_id
        convert_objectid_to_string(event_doc)
        
        logger.info(f"Created event: {event_data.title} for user {user_id}")
        return EventInDB(**event_doc)

    async def get_event_by_id(self, event_id: str, user_id: str) -> Optional[EventInDB]:
        """Get event by ID (only if it belongs to the user)"""
        try:
            event_doc = await self.collection.find_one({
                "_id": ObjectId(event_id),
                "user_id": user_id
            })
            if event_doc:
                convert_objectid_to_string(event_doc)
                return EventInDB(**event_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting event {event_id}: {e}")
            return None

    async def get_user_events(self, 
                            user_id: str,
                            start_date: Optional[datetime] = None,
                            end_date: Optional[datetime] = None,
                            event_types: Optional[List[EventType]] = None,
                            limit: int = 100) -> List[EventInDB]:
        """Get user's events with optional filters"""
        try:
            query = {"user_id": user_id}
            
            # Date range filter
            if start_date or end_date:
                date_filter = {}
                if start_date:
                    date_filter["$gte"] = start_date
                if end_date:
                    date_filter["$lte"] = end_date
                query["start_date"] = date_filter
            
            # Event type filter
            if event_types:
                query["event_type"] = {"$in": event_types}

            cursor = self.collection.find(query).limit(limit).sort("start_date", ASCENDING)
            events = []
            async for event_doc in cursor:
                convert_objectid_to_string(event_doc)
                events.append(EventInDB(**event_doc))
            
            return events
        except Exception as e:
            logger.error(f"Error getting events for user {user_id}: {e}")
            return []

    async def update_event(self, event_id: str, event_data: EventUpdate, user_id: str) -> Optional[EventInDB]:
        """Update event (only if it belongs to the user)"""
        try:
            update_data = event_data.dict(exclude_unset=True)
            if not update_data:
                return await self.get_event_by_id(event_id, user_id)

            update_data["updated_at"] = datetime.utcnow()

            result = await self.collection.update_one(
                {"_id": ObjectId(event_id), "user_id": user_id},
                {"$set": update_data}
            )

            if result.modified_count:
                return await self.get_event_by_id(event_id, user_id)
            return None
        except Exception as e:
            logger.error(f"Error updating event {event_id}: {e}")
            return None

    async def delete_event(self, event_id: str, user_id: str) -> bool:
        """Delete event (only if it belongs to the user)"""
        try:
            if not ObjectId.is_valid(event_id):
                logger.error(f"Invalid ObjectId format for event_id: {event_id}")
                return False
                
            result = await self.collection.delete_one({
                "_id": ObjectId(event_id),
                "user_id": user_id
            })
            
            if result.deleted_count > 0:
                logger.info(f"Successfully deleted event {event_id} for user {user_id}")
                return True
            else:
                logger.warning(f"No event found with id {event_id} for user {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting event {event_id}: {e}")
            return False

    async def get_events_by_date_range(self, 
                                     user_id: str,
                                     start_date: datetime,
                                     end_date: datetime) -> List[EventInDB]:
        """Get events in a specific date range"""
        try:
            query = {
                "user_id": user_id,
                "$or": [
                    # Events that start within the range
                    {
                        "start_date": {
                            "$gte": start_date,
                            "$lte": end_date
                        }
                    },
                    # Events that end within the range
                    {
                        "end_date": {
                            "$gte": start_date,
                            "$lte": end_date
                        }
                    },
                    # Events that span the entire range
                    {
                        "start_date": {"$lte": start_date},
                        "end_date": {"$gte": end_date}
                    }
                ]
            }
            
            cursor = self.collection.find(query).sort("start_date", ASCENDING)
            events = []
            async for event_doc in cursor:
                convert_objectid_to_string(event_doc)
                events.append(EventInDB(**event_doc))
            
            return events
        except Exception as e:
            logger.error(f"Error getting events by date range for user {user_id}: {e}")
            return []

    async def get_upcoming_events(self, user_id: str, days: int = 7) -> List[EventInDB]:
        """Get user's upcoming events (within specified days)"""
        try:
            start_date = datetime.utcnow()
            end_date = start_date + timedelta(days=days)
            
            query = {
                "user_id": user_id,
                "start_date": {
                    "$gte": start_date,
                    "$lte": end_date
                }
            }
            
            cursor = self.collection.find(query).sort("start_date", ASCENDING)
            events = []
            async for event_doc in cursor:
                convert_objectid_to_string(event_doc)
                events.append(EventInDB(**event_doc))
            
            return events
        except Exception as e:
            logger.error(f"Error getting upcoming events for user {user_id}: {e}")
            return []

    async def get_events_by_type(self, user_id: str, event_type: EventType) -> List[EventInDB]:
        """Get user's events by type"""
        try:
            query = {"user_id": user_id, "event_type": event_type}
            cursor = self.collection.find(query).sort("start_date", DESCENDING)
            
            events = []
            async for event_doc in cursor:
                convert_objectid_to_string(event_doc)
                events.append(EventInDB(**event_doc))
            
            return events
        except Exception as e:
            logger.error(f"Error getting events by type for user {user_id}: {e}")
            return []

    async def search_events(self, 
                          user_id: str,
                          search_term: str,
                          limit: int = 20) -> List[EventInDB]:
        """Search user's events by title, description, or location"""
        try:
            query = {
                "user_id": user_id,
                "$or": [
                    {"title": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}},
                    {"location": {"$regex": search_term, "$options": "i"}},
                    {"tags": {"$in": [search_term]}}
                ]
            }
            
            cursor = self.collection.find(query).limit(limit).sort("start_date", DESCENDING)
            events = []
            async for event_doc in cursor:
                convert_objectid_to_string(event_doc)
                events.append(EventInDB(**event_doc))
            
            return events
        except Exception as e:
            logger.error(f"Error searching events for user {user_id}: {e}")
            return []

    async def create_birthday_reminder(self, 
                                     user_id: str,
                                     person_name: str,
                                     birthday_date: datetime,
                                     reminder_days_before: List[int] = [7, 1],
                                     notes: Optional[str] = None) -> List[EventInDB]:
        """Create birthday reminder events"""
        created_events = []
        
        try:
            # Create the main birthday event
            birthday_event = EventCreate(
                title=f"{person_name}'s Birthday",
                description=notes or f"Birthday reminder for {person_name}",
                start_date=birthday_date,
                all_day=True,
                event_type=EventType.BIRTHDAY,
                priority=EventPriority.MEDIUM,
                tags=["birthday", person_name.lower()],
                reminder_minutes=[60],  # 1 hour before (even though it's all day)
                created_by_ai=True,
                ai_context=f"Created from natural language: birthday reminder for {person_name}"
            )
            
            main_event = await self.create_event(birthday_event, user_id)
            created_events.append(main_event)
            
            # Create reminder events for specified days before
            for days_before in reminder_days_before:
                if days_before > 0:
                    reminder_date = birthday_date - timedelta(days=days_before)
                    reminder_event = EventCreate(
                        title=f"Reminder: {person_name}'s Birthday in {days_before} day{'s' if days_before > 1 else ''}",
                        description=f"Don't forget! {person_name}'s birthday is on {birthday_date.strftime('%B %d')}. {notes or ''}",
                        start_date=reminder_date.replace(hour=9, minute=0),  # 9 AM reminder
                        end_date=reminder_date.replace(hour=9, minute=15),   # 15 min duration
                        event_type=EventType.REMINDER,
                        priority=EventPriority.HIGH if days_before == 1 else EventPriority.MEDIUM,
                        tags=["birthday", "reminder", person_name.lower()],
                        reminder_minutes=[15, 60],  # 15 min and 1 hour before
                        created_by_ai=True,
                        ai_context=f"Birthday reminder created from natural language"
                    )
                    
                    reminder = await self.create_event(reminder_event, user_id)
                    created_events.append(reminder)
            
            logger.info(f"Created birthday reminder for {person_name} with {len(created_events)} events")
            return created_events
            
        except Exception as e:
            logger.error(f"Error creating birthday reminder: {e}")
            # Try to cleanup any created events
            for event in created_events:
                try:
                    await self.delete_event(event.id, user_id)
                except:
                    pass
            return []

    async def create_quick_reminder(self,
                                  user_id: str,
                                  title: str,
                                  remind_at: datetime,
                                  description: Optional[str] = None,
                                  priority: EventPriority = EventPriority.MEDIUM) -> EventInDB:
        """Create a quick reminder event"""
        try:
            reminder_event = EventCreate(
                title=title,
                description=description or f"Reminder: {title}",
                start_date=remind_at,
                end_date=remind_at + timedelta(minutes=15),  # Default 15 min duration
                event_type=EventType.REMINDER,
                priority=priority,
                tags=["reminder", "ai-created"],
                reminder_minutes=[15, 60],  # Remind 15 min and 1 hour before
                created_by_ai=True,
                ai_context="Created from natural language reminder request"
            )
            
            return await self.create_event(reminder_event, user_id)
            
        except Exception as e:
            logger.error(f"Error creating quick reminder: {e}")
            raise

# Global event service instance
event_service_instance = None

def get_event_service() -> EventService:
    """Get the event service instance for dependency injection"""
    global event_service_instance
    if event_service_instance is None:
        from app.database.mongodb import get_database
        database = get_database()
        event_service_instance = EventService(database)
    return event_service_instance