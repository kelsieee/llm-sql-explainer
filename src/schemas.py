from pydantic import BaseModel
#w6 - the shape of a valid answer 
class Explanation(BaseModel):
    summary: str
    inputs: list[str]
    outputs: list[str]
    risks: list[str]