from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel
from typing import List , Optional


load_dotenv()

llm = ChatMistralAI(
    model = "mistral-small-latest"
)

class Movie(BaseModel):
    title : str
    release_year : int
    genre : List[str]
    director : str
    cast : Optional[str]
    rating : Optional[float]
    summary : str

parser = PydanticOutputParser(pydantic_object = Movie)

template = ChatPromptTemplate(
    [
        ("system" , 
         """Extract movie information from the paragraph {format_instructions}"""
         ),
         ("human" , 
          "{paragraph}"
          )
    ]
)



prompt = input("Give your movie paragaph : ")
final_prompt = template.invoke({
    "paragraph" : prompt,
    "format_instructions" : parser.get_format_instructions()
}
)

response = llm.invoke(final_prompt)
print(response.content)