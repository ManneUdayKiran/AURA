from typing import Optional, List
from datetime import datetime
from pymongo import DESCENDING
from bson import ObjectId
import logging

from app.models.chat import (
    ConversationInDB, ConversationCreate, ConversationUpdate,
    MessageInDB, MessageCreate, MessageType, MessageRole
)

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, database):
        self.database = database
        self.conversations_collection = database.conversations
        self.messages_collection = database.messages

    # Conversation methods
    async def create_conversation(self, conversation_data: ConversationCreate, user_id: str) -> ConversationInDB:
        """Create a new conversation"""
        conversation_doc = {
            **conversation_data.dict(),
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "message_count": 0
        }

        result = await self.conversations_collection.insert_one(conversation_doc)
        conversation_doc["_id"] = str(result.inserted_id)  # Convert ObjectId to string
        
        logger.info(f"Created conversation: {conversation_data.title} for user {user_id}")
        return ConversationInDB(**conversation_doc)

    async def get_conversation_by_id(self, conversation_id: str, user_id: str) -> Optional[ConversationInDB]:
        """Get conversation by ID (only if it belongs to the user)"""
        try:
            conversation_doc = await self.conversations_collection.find_one({
                "_id": ObjectId(conversation_id),
                "user_id": user_id
            })
            if conversation_doc:
                conversation_doc["_id"] = str(conversation_doc["_id"])  # Convert ObjectId to string
                return ConversationInDB(**conversation_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting conversation {conversation_id}: {e}")
            return None

    async def get_user_conversations(self, 
                                   user_id: str,
                                   skip: int = 0,
                                   limit: int = 50) -> List[ConversationInDB]:
        """Get user's conversations"""
        try:
            query = {"user_id": user_id}
            cursor = self.conversations_collection.find(query).skip(skip).limit(limit).sort("updated_at", DESCENDING)
            
            conversations = []
            async for conversation_doc in cursor:
                conversation_doc["_id"] = str(conversation_doc["_id"])  # Convert ObjectId to string
                conversations.append(ConversationInDB(**conversation_doc))
            
            return conversations
        except Exception as e:
            logger.error(f"Error getting conversations for user {user_id}: {e}")
            return []

    async def update_conversation(self, 
                                conversation_id: str, 
                                conversation_data: ConversationUpdate, 
                                user_id: str) -> Optional[ConversationInDB]:
        """Update conversation (only if it belongs to the user)"""
        try:
            update_data = conversation_data.dict(exclude_unset=True)
            if not update_data:
                return await self.get_conversation_by_id(conversation_id, user_id)

            update_data["updated_at"] = datetime.utcnow()

            result = await self.conversations_collection.update_one(
                {"_id": ObjectId(conversation_id), "user_id": user_id},
                {"$set": update_data}
            )

            if result.modified_count:
                return await self.get_conversation_by_id(conversation_id, user_id)
            return None
        except Exception as e:
            logger.error(f"Error updating conversation {conversation_id}: {e}")
            return None

    async def delete_conversation(self, conversation_id: str, user_id: str) -> bool:
        """Delete conversation and all its messages"""
        try:
            # Delete all messages in the conversation
            await self.messages_collection.delete_many({
                "conversation_id": conversation_id,
                "user_id": user_id
            })
            
            # Delete the conversation
            result = await self.conversations_collection.delete_one({
                "_id": ObjectId(conversation_id),
                "user_id": user_id
            })
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting conversation {conversation_id}: {e}")
            return False

    # Message methods
    async def create_message(self, message_data: MessageCreate, user_id: str) -> MessageInDB:
        """Create a new message"""
        message_doc = {
            **message_data.dict(),
            "user_id": user_id,
            "created_at": datetime.utcnow()
        }

        result = await self.messages_collection.insert_one(message_doc)
        message_doc["_id"] = str(result.inserted_id)  # Convert ObjectId to string
        
        # Update conversation's message count and last updated time
        await self.conversations_collection.update_one(
            {"_id": ObjectId(message_data.conversation_id), "user_id": user_id},
            {
                "$inc": {"message_count": 1},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        
        logger.info(f"Created message in conversation {message_data.conversation_id}")
        return MessageInDB(**message_doc)

    async def get_conversation_messages(self, 
                                      conversation_id: str, 
                                      user_id: str,
                                      skip: int = 0,
                                      limit: int = 100) -> List[MessageInDB]:
        """Get messages for a conversation"""
        try:
            query = {
                "conversation_id": conversation_id,
                "user_id": user_id
            }
            
            cursor = self.messages_collection.find(query).skip(skip).limit(limit).sort("created_at", 1)  # Ascending for chat order
            
            messages = []
            async for message_doc in cursor:
                message_doc["_id"] = str(message_doc["_id"])  # Convert ObjectId to string
                messages.append(MessageInDB(**message_doc))
            
            return messages
        except Exception as e:
            logger.error(f"Error getting messages for conversation {conversation_id}: {e}")
            return []

    async def get_message_by_id(self, message_id: str, user_id: str) -> Optional[MessageInDB]:
        """Get message by ID"""
        try:
            message_doc = await self.messages_collection.find_one({
                "_id": ObjectId(message_id),
                "user_id": user_id
            })
            if message_doc:
                message_doc["_id"] = str(message_doc["_id"])  # Convert ObjectId to string
                return MessageInDB(**message_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting message {message_id}: {e}")
            return None

    async def delete_message(self, message_id: str, user_id: str) -> bool:
        """Delete a message"""
        try:
            # Get message to get conversation_id
            message = await self.get_message_by_id(message_id, user_id)
            if not message:
                return False
            
            # Delete the message
            result = await self.messages_collection.delete_one({
                "_id": ObjectId(message_id),
                "user_id": user_id
            })
            
            if result.deleted_count > 0:
                # Update conversation's message count
                await self.conversations_collection.update_one(
                    {"_id": ObjectId(message.conversation_id), "user_id": user_id},
                    {
                        "$inc": {"message_count": -1},
                        "$set": {"updated_at": datetime.utcnow()}
                    }
                )
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error deleting message {message_id}: {e}")
            return False

    async def search_conversations(self, 
                                 user_id: str,
                                 search_term: str,
                                 limit: int = 20) -> List[ConversationInDB]:
        """Search user's conversations by title"""
        try:
            query = {
                "user_id": user_id,
                "title": {"$regex": search_term, "$options": "i"}
            }
            
            cursor = self.conversations_collection.find(query).limit(limit).sort("updated_at", DESCENDING)
            conversations = []
            async for conversation_doc in cursor:
                conversation_doc["_id"] = str(conversation_doc["_id"])  # Convert ObjectId to string
                conversations.append(ConversationInDB(**conversation_doc))
            
            return conversations
        except Exception as e:
            logger.error(f"Error searching conversations for user {user_id}: {e}")
            return []

    async def search_messages(self, 
                            user_id: str,
                            search_term: str,
                            conversation_id: Optional[str] = None,
                            limit: int = 50) -> List[MessageInDB]:
        """Search messages by content"""
        try:
            query = {
                "user_id": user_id,
                "content": {"$regex": search_term, "$options": "i"}
            }
            
            if conversation_id:
                query["conversation_id"] = conversation_id
            
            cursor = self.messages_collection.find(query).limit(limit).sort("created_at", DESCENDING)
            messages = []
            async for message_doc in cursor:
                message_doc["_id"] = str(message_doc["_id"])  # Convert ObjectId to string
                messages.append(MessageInDB(**message_doc))
            
            return messages
        except Exception as e:
            logger.error(f"Error searching messages for user {user_id}: {e}")
            return []

    async def get_recent_messages(self, user_id: str, limit: int = 10) -> List[MessageInDB]:
        """Get user's most recent messages across all conversations"""
        try:
            query = {"user_id": user_id}
            cursor = self.messages_collection.find(query).limit(limit).sort("created_at", DESCENDING)
            
            messages = []
            async for message_doc in cursor:
                message_doc["_id"] = str(message_doc["_id"])  # Convert ObjectId to string
                messages.append(MessageInDB(**message_doc))
            
            return messages
        except Exception as e:
            logger.error(f"Error getting recent messages for user {user_id}: {e}")
            return []

    async def get_chat_statistics(self, user_id: str) -> dict:
        """Get comprehensive chat statistics for user"""
        try:
            total_conversations = await self.conversations_collection.count_documents({"user_id": user_id})
            total_messages = await self.messages_collection.count_documents({"user_id": user_id})
            
            # Get message type breakdown
            pipeline = [
                {"$match": {"user_id": user_id}},
                {"$group": {"_id": "$type", "count": {"$sum": 1}}}
            ]
            
            message_types = {}
            async for doc in self.messages_collection.aggregate(pipeline):
                message_types[doc["_id"]] = doc["count"]
            
            return {
                "total_conversations": total_conversations,
                "total_messages": total_messages,
                "avg_messages_per_conversation": total_messages / total_conversations if total_conversations > 0 else 0,
                "message_types": message_types
            }
        except Exception as e:
            logger.error(f"Error getting chat statistics for user {user_id}: {e}")
            return {
                "total_conversations": 0,
                "total_messages": 0,
                "avg_messages_per_conversation": 0,
                "message_types": {}
            }