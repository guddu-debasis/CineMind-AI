from dotenv import load_dotenv
import os
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent 
from langchain_core.messages import HumanMessage,SystemMessage,AIMessage
from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage
import re
from pydantic import BaseModel,Field
from langchain.agents.structured_output import ToolStrategy
import requests

load_dotenv()

# class UserDetails(BaseModel):
#     name: str | None
#     age: int | None
#     job: str | None


class Movie(BaseModel):
    """A movie with details."""
    title: str = Field(..., description="The title of the movie")
    year: int = Field(..., description="The year the movie was released")
    director: str = Field(..., description="The director of the movie")
    rating: float = Field(..., description="The movie's rating out of 10")

# @tool
# def extract_user_details(text: str) -> dict:

#     """
#     Extract structured user information from free-form text.

#     This function parses a natural language sentence and attempts to extract
#     the user's name, age, and job title using regular expressions.

#     Expected text patterns include phrases like:
#     - "I'm John Doe"
#     - "I am 28 years old"
#     - "I work as a Software Engineer"

#     Parameters
#     ----------
#     text : str
#         A free-form text string containing user details.

#     Returns
#     -------
#     dict
#         `A dictionary with the following keys: in the format of {UserDetails}`
     
#     """

#     name = None
#     age = None
#     job = None

#     # Name: "I'm John Doe" or "I am John Doe"
#     name_match = re.search(
#         r"(?:i am|i'm)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
#         text,
#         re.IGNORECASE
#     )
#     if name_match:
#         name = name_match.group(1)

#     # Age: "I'm 28 years old"
#     age_match = re.search(
#         r"(\d{1,3})\s*years?\s*old",
#         text,
#         re.IGNORECASE
#     )
#     if age_match:
#         age = int(age_match.group(1))

#     # Job: "I work as a Software Engineer"
#     job_match = re.search(
#         r"(?:i work as|i am a|i am an)\s+([A-Za-z\s]+)",
#         text,
#         re.IGNORECASE
#     )
#     if job_match:
#         job = job_match.group(1).strip().title()

#     return {
#         "name": name,
#         "age": age,
#         "job": job
#     }


TMDB_ACCESS_TOKEN = os.getenv("TMDB_ACCESS_TOKEN")
HEADERS = {
    "accept": "application/json",
    "Authorization": f"Bearer {TMDB_ACCESS_TOKEN}"
}

@tool
def movie_info_tool(movie_title: str) -> str:
    """
    Useful for when you need to find details about a movie. 
    Input should be a movie title. Returns title, director, year, and rating.
    """
    search_url = "https://api.themoviedb.org/3/search/movie"
    params = {"query": movie_title, "language": "en-US"}
    
    try:
        # Step 1: Search for the movie
        search_response = requests.get(search_url, headers=HEADERS, params=params)
        search_response.raise_for_status()
        results = search_response.json().get('results', [])
        
        if not results:
            return f"Sorry, I couldn't find any movie titled '{movie_title}'."
        
        movie = results[0]
        movie_id = movie['id']
        
        # Step 2: Get credits to find the Director
        credits_url = f"https://api.themoviedb.org/3/movie/{movie_id}/credits"
        credits_response = requests.get(credits_url, headers=HEADERS)
        credits_response.raise_for_status()
        crew = credits_response.json().get('crew', [])
        
        director = next((member['name'] for member in crew if member['job'] == 'Director'), "Unknown")
        
        # Step 3: Format the output
        output = (
            f"Title: {movie.get('title')}\n"
            f"Director: {director}\n"
            f"Release Year: {movie.get('release_date', 'N/A')[:4]}\n"
            f"Rating: {movie.get('vote_average', 'N/A')}/10"
        )
        return output

    except Exception as e:
        return f"An error occurred while fetching movie data: {e}"



@wrap_tool_call
def handle_tool_errors(request, handler):
    """Handle tool execution errors with custom messages."""
    try:
        return handler(request)
    except Exception as e:
        # Return a custom error message to the model
        return ToolMessage(
            content=f"Tool error: Please check your input and try again. ({str(e)})",
            tool_call_id=request.tool_call["id"]
        )

llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0)

agent=create_agent(
    model=llm,
    tools=[movie_info_tool],
    middleware=[handle_tool_errors],
    response_format=ToolStrategy(Movie),
    system_prompt = SystemMessage(
    content=[
        {
            "type": "text",
            "text": "You are an AI assistant that finding user anser in format {Movie} fetch information about movies from Tool {movie_info_tool}"
        },
        {
            "type": "text",
            "text": (
                "extract the following details:\n"
                "1. Title\n"
                "2. Year\n"
                "3. Job Director\n"
                "4. Ratings"
                "After extract the details, respond with:\n"
                "- A summary"
                "if not found, respond with 'Movie not found'"
            ),
            "cache_control": {"type": "ephemeral"}
        }
    ]
)
)

def process_movie_query(query: str):
    """
    Process the movie query using the agent.
    """
    result = agent.invoke({
        "messages": [
            HumanMessage(content=query)
        ]
    })
    return result["messages"][-1].content

if __name__ == "__main__":
    user_input = input("Enter your query Movie: ")
    print(process_movie_query(user_input))


# print(result.usage_metadata)