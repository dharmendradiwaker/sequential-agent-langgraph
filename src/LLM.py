from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv


#Load env file
load_dotenv()

#get api keys
groq_model = os.getenv(key="GROQ_API_KEY")
open_weather = os.getenv(key="OPENWEATHER_API_KEY")


#Define llm model
llm = ChatGroq(model="openai/gpt-oss-20b",
    temperature=0.0,
    max_retries=2)
