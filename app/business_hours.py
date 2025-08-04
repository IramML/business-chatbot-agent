from typing import Optional, List
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from sqlalchemy import text
from datetime import datetime
from app.database import get_session

class BusinessHoursInput(BaseModel):
    day: Optional[str] = Field(default=None, description="Specific day to check (monday, tuesday, etc.) or leave empty for current status")

class BusinessHoursTool(BaseTool):
    name: str = "business_hours"
    description: str = "Check business hours for today or a specific day. Leave day empty to get current status and all hours."
    args_schema: type = BusinessHoursInput
    
    def _run(self, day: Optional[str] = None) -> str:
        try:
            with get_session() as session:
                # Get current day info
                current_time = datetime.now()
                current_weekday = current_time.weekday()
                if current_weekday == 6:  # Sunday is 6 in Python, 0 in our DB
                    current_weekday = 0
                else:
                    current_weekday += 1
                
                days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
                current_day_name = days[current_weekday]
                
                if day:
                    # Handle "today" specifically
                    if day.lower() in ['today', 'now']:
                        day = current_day_name.lower()
                    
                    weekday_map = {
                        'monday': 1, 'tuesday': 2, 'wednesday': 3, 'thursday': 4,
                        'friday': 5, 'saturday': 6, 'sunday': 0
                    }
                    weekday_num = weekday_map.get(day.lower())
                    if weekday_num is None:
                        return f"Invalid day: {day}. Use monday, tuesday, etc. or leave empty for current status."
                    
                    result = session.execute(
                        text("SELECT * FROM business_hours WHERE weekday = :weekday"),
                        {"weekday": weekday_num}
                    ).fetchone()
                    
                    if not result:
                        return f"No hours configured for {day}"
                    
                    if result.is_closed:
                        return f"Closed on {day.capitalize()}"
                    else:
                        # Convert timedelta to time string if needed
                        open_time = result.open_time
                        close_time = result.close_time
                        
                        if hasattr(open_time, 'total_seconds'):  # It's a timedelta
                            open_seconds = int(open_time.total_seconds())
                            open_time = f"{open_seconds // 3600:02d}:{(open_seconds % 3600) // 60:02d}"
                        
                        if hasattr(close_time, 'total_seconds'):  # It's a timedelta
                            close_seconds = int(close_time.total_seconds())
                            close_time = f"{close_seconds // 3600:02d}:{(close_seconds % 3600) // 60:02d}"
                        
                        return f"{day.capitalize()}: {open_time} - {close_time}"
                else:
                    # No specific day requested - show all hours + current status
                    results = session.execute(
                        text("SELECT * FROM business_hours ORDER BY weekday")
                    ).fetchall()
                    
                    result_text = f"Today is {current_day_name}.\n\nBusiness Hours:\n\n"
                    
                    for hours in results:
                        day_name = days[hours.weekday]
                        
                        # Convert timedelta to time string if needed
                        open_time = hours.open_time
                        close_time = hours.close_time
                        
                        if hasattr(open_time, 'total_seconds'):  # It's a timedelta
                            open_seconds = int(open_time.total_seconds())
                            open_time = f"{open_seconds // 3600:02d}:{(open_seconds % 3600) // 60:02d}"
                        
                        if hasattr(close_time, 'total_seconds'):  # It's a timedelta
                            close_seconds = int(close_time.total_seconds())
                            close_time = f"{close_seconds // 3600:02d}:{(close_seconds % 3600) // 60:02d}"
                        
                        if hours.is_closed:
                            result_text += f"{day_name}: Closed\n"
                        else:
                            result_text += f"{day_name}: {open_time} - {close_time}\n"
                    
                    # Current status
                    current_hours = next((h for h in results if h.weekday == current_weekday), None)
                    if current_hours and not current_hours.is_closed:
                        current_time_only = current_time.time()
                        
                        # Convert timedelta to time if needed
                        open_time = current_hours.open_time
                        close_time = current_hours.close_time
                        
                        if hasattr(open_time, 'total_seconds'):  # It's a timedelta
                            open_seconds = int(open_time.total_seconds())
                            open_time = datetime.min.time().replace(
                                hour=open_seconds // 3600,
                                minute=(open_seconds % 3600) // 60
                            )
                        
                        if hasattr(close_time, 'total_seconds'):  # It's a timedelta
                            close_seconds = int(close_time.total_seconds())
                            close_time = datetime.min.time().replace(
                                hour=close_seconds // 3600,
                                minute=(close_seconds % 3600) // 60
                            )
                        
                        if open_time <= current_time_only <= close_time:
                            result_text += f"\nWe are currently OPEN until {close_time}"
                        else:
                            if current_time_only < open_time:
                                result_text += f"\nWe are currently CLOSED. Opening at {open_time}"
                            else:
                                result_text += f"\nWe are currently CLOSED. Next opening: tomorrow"
                    else:
                        result_text += "\nWe are currently CLOSED today"
                    
                    return result_text
                    
        except Exception as e:
            return f"Error checking business hours: {e}"

class EscalateInput(BaseModel):
    message: str = Field(description="Message or issue to escalate to human support")
    customer_info: Optional[str] = Field(default=None, description="Additional customer information")

class EscalateTool(BaseTool):
    name: str = "escalate_to_human"
    description: str = "Escalate complex issues or customer requests to human support. Use when the chatbot cannot resolve the issue."
    args_schema: type = EscalateInput
    
    def _run(self, message: str, customer_info: Optional[str] = None) -> str:
        try:
            from app.conversations import ConversationRepository
            
            repo = ConversationRepository()
            notes = f"Customer message: {message}"
            if customer_info:
                notes += f"\nCustomer info: {customer_info}"
            
            conversation = repo.create(notes)
            repo.escalate(conversation.id, "Customer request for human support")
            
            return f"Your request has been escalated to our support team (Ticket #{conversation.id}). A human representative will contact you within 24 hours. Is there anything else I can help you with in the meantime?"
            
        except Exception as e:
            return f"Failed to escalate request: {e}"

def get_all_business_tools() -> List[BaseTool]:
    return [BusinessHoursTool(), EscalateTool()]