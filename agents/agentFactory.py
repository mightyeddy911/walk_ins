from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_ollama import ChatOllama

def create_job_agent(model_name:str,**kwargs):
    """
    Creates a LangChain 1.x agent with structured output.
    """
    print(f"creating agent...{model_name}")
    # llm = init_chat_model(model=model_name,)
    llm = ChatOllama(
        model="qwen3-vl:4b",
        base_url="http://localhost:11434",
        temperature=0,
        num_ctx=8192,
    )

    agent = create_agent(model=llm,**kwargs)
    return agent