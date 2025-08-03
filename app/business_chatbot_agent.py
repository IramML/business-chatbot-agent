
import os
from typing import List, Dict, Any, Optional

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate

class BusinessChatbotAgent:
    def __init__(self, ) -> None:
        llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)
        prompt_template = self._get_agent_prompt()
        prompt = PromptTemplate.from_template(prompt_template)

        self.tools = [
        ]
        agent = create_react_agent(llm=llm, tools=self.tools, prompt=prompt)

        self.executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            handle_parsing_errors=True,
            max_iterations=10,
            verbose=True
        )

    def _get_agent_prompt(self):
        template_path = os.path.join(os.path.dirname(__file__), "business_chatbot_prompt.txt")
        with open(template_path, "r", encoding="utf-8") as f:
            raw_template = f.read()
        return raw_template

    def invoke(self, user_input: str,
               chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Talk to the agent and keep the DB conversation row in sync."""
    

        payload = {
            "input": user_input,
            "chat_history": chat_history or []
        }

        result = self.executor.invoke(payload)
        assistant_reply = result["output"]

        return assistant_reply

if __name__ == "__main__":
    from dotenv import load_dotenv

    load_dotenv()        

    agent = BusinessChatbotAgent()
    first_user_message = "Hi! Are you open today?"
    first_agent_reply = agent.invoke(first_user_message)
    
    print(first_agent_reply)

    second_user_message = "Great. I'd like two speciality coffees please."
    follow_up = agent.invoke(
        second_user_message,
        [first_user_message, first_agent_reply]
    )

    print(follow_up)
