from dotenv import load_dotenv
import os

load_dotenv()  

GEMINI_API_KEY   = os.getenv("GEMINI_API_KEY")    
GOOGLE_API_KEY   = os.getenv("GOOGLE_API_KEY")    
GOOGLE_CSE_ID    = os.getenv("GOOGLE_CSE_ID")    

GEMINI_MODEL     = "gemini-2.5-flash"             

MAX_PAPERS       = 8    
MAX_PAGES_PDF    = 10   