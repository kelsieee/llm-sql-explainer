from pathlib import Path
from ask import ask

# w5 - run 5 different prompts in same code 
"""
It's a script I run by hand. It sends the same PL/SQL code to the model once per system prompt in prompts/,
 and prints each answer, so I can compare how the prompt changes the result.
"""

code = Path("samples/give_raise.sql").read_text()
question = "Explain this PL/SQL procedure:\n\n" + code

for path in sorted(Path("prompts").glob("*.txt")): # in the prompts folder, find everything ending in txt, sort. take them one at a time and call the current one
    system = path.read_text().strip() #removes blank lines at the beginning and end of the text
    print("=" * 60) #repeats the = sign 60 times for divider
    print(path.name, "|", system[:80])#prints the file name and the first 80 characters of the system prompt 
    print(ask(question, system)) #main line. calls the ask function from ask.py, passing in the question and system prompt. prints the answer

