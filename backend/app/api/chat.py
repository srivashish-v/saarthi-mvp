from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import (
    ChatHistoryMessage,
    ChatHistoryResponse,
    ChatMessageRequest,
    ChatMessageResponse,
)
from app.services.chat_service import (
    clear_chat_history,
    generate_chat_response,
    get_chat_history,
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post(
    "/message",
    response_model=ChatMessageResponse,
)
def send_message(
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    ),
):
    return generate_chat_response(
        db=db,
        user_id=current_user.id,
        message=payload.message,
        context=payload.context,
    )


@router.get(
    "/history",
    response_model=ChatHistoryResponse,
)
def chat_history(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    ),
):
    messages = get_chat_history(
        db=db,
        user_id=current_user.id,
        limit=limit,
    )

    return {
        "messages": [
            ChatHistoryMessage(
                id=item.id,
                role=item.role,
                content=item.content,
                context=item.context,
                created_at=item.created_at,
            )
            for item in messages
        ]
    }


@router.delete(
    "/history",
)
def delete_chat_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    ),
):
    clear_chat_history(
        db=db,
        user_id=current_user.id,
    )

    return {
        "status": "success",
        "message": "Chat history cleared.",
    }