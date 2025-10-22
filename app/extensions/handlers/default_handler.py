import logging

from comet import entity

from app.constants import UserIntent
from app.main import app
from app.models import DialogueResponder, Request
from multi_agents.flows import chat_normal


@app.handle(default=True)
async def default_handler(_request: Request, responder: DialogueResponder, _session: entity.Session) -> None:
    logging.info("This request is not belong to any defined intents.")
    responder.reply("I'm sorry, I don't understand what you're asking. Please try again.")
    return


@app.handle(intent=UserIntent.qna)
async def multi_agent_handler(_request: Request, responder: DialogueResponder, session: entity.Session) -> None:
    logging.info("This request is not belong to any defined intents.")

    # Run the chat
    run_result, steps = await chat_normal(session_id=str(session.id), user_query=_request.text)
    responder.metadata["steps"] = steps
    responder.reply(run_result)
    return


# @app.handle(intent=UserIntent.clear_context)
# async def clear_handler(_request: Request, responder: DialogueResponder, _session: entity.Session) -> None:
#     await chat_sv.clear_history(session_id=str(_session.id))
#     await chat_sv.clear_group_ctx(session_id=str(_session.id))
#     await chat_sv.clear_deps(session_id=str(_session.id))
#     responder.reply(f"Clear history for session_id: {_session.id}")
#     return
