from ..models.schema import AgentSchema
from ..utils.llm_choice import get_llm

def curate_question(state: AgentSchema) -> AgentSchema:
    user_question=state.user_question
    llm=get_llm("low")
    response=llm.invoke(f"Curate the following question: {user_question}")
    state.curated_ques=response
    return state