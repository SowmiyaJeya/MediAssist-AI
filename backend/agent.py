import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage
from db import run_query
from langchain_core.messages import SystemMessage

load_dotenv()

# -------- TOOLS --------

@tool
def get_patient(name: str):
    """Get patient details by name"""
    try:
        result = run_query(
            "SELECT * FROM patients WHERE name=:name",
            {"name": name}
        )
        return str(result) if result else "No patient found"
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def book_appointment(name: str, doctor: str, date: str):
    """Book an appointment for a patient. Requires patient name, doctor name, and date."""
    try:
        patient = run_query(
            "SELECT id FROM patients WHERE name=:name",
            {"name": name}
        )

        if not patient:
            return "Patient not found"

        pid = patient[0]["id"]

        run_query(
            """INSERT INTO appointments (patient_id, doctor_name, date, status)
               VALUES (:pid, :doc, :date, 'booked')""",
            {"pid": pid, "doc": doctor, "date": date}
        )

        return f"Appointment booked for {name} with {doctor} on {date}"

    except Exception as e:
        return f"Error: {str(e)}"


@tool
def symptom_checker(symptoms: str):
    """Analyze patient symptoms and suggest possible conditions."""
    s = symptoms.lower()

    if "fever" in s:
        return "Possible infection"
    if "chest pain" in s:
        return "Emergency - cardiac risk"

    return "Consult doctor"


# -------- TOOL REGISTRY --------

tools = [get_patient, book_appointment, symptom_checker]
tool_map = {t.name: t for t in tools}

# -------- LLM SETUP --------

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

llm_with_tools = llm.bind_tools(tools)

# -------- AGENT LOOP --------

def run_agent(query: str, max_iterations: int = 5):
    messages = [
    SystemMessage(content="""
            You are a medical assistant.

            Return ONLY valid JSON.

            Format:
            {
            "action": "string",
            "status": "string",
            "data": "string"
            }

            Rules:
            - Do not return plain text
            - Always return JSON
            - Keep response concise
            """),
                HumanMessage(content=query)
            ]

    for step in range(max_iterations):
        print(f"\n--- Iteration {step+1} ---")

        response = llm_with_tools.invoke(messages)
        messages.append(response)

        print("LLM Response:", response.content)
        print("Tool Calls:", response.tool_calls)

        # ✅ If no tool call → final answer
        if not response.tool_calls:
            return response.content

        # ✅ Execute tool calls
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]

            print(f"Calling Tool: {tool_name} | Args: {tool_args}")

            try:
                if tool_name not in tool_map:
                    result = f"Unknown tool: {tool_name}"
                else:
                    result = tool_map[tool_name].invoke(tool_args)

            except Exception as e:
                result = f"Tool execution error: {str(e)}"

            print("Tool Result:", result)

            # ✅ Send tool result back to LLM
            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_id
                )
            )

    # ❌ If loop exceeds limit
    return "Error: Max iterations reached. Possible infinite loop."


# -------- TEST --------

if __name__ == "__main__":
    query = "Book appointment for John with Dr. Smith tomorrow"
    result = run_agent(query)
    print("\nFinal Output:", result)