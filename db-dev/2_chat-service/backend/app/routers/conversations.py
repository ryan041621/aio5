from uuid import UUID
from fastapi import APIRouter, HTTPException
from app.db import supabase
from app.schemas import ConversationCreate, ConversationOut, ConversationUpdate, MessageCreate, MessageOut
import json
from app.redis_client import r

router = APIRouter(prefix="/conversations", tags=["conversations"])

MESSAGES_CACHE_TTL_SECONDS = 300

def _messages_cache_key(conversation_id: UUID) -> str:
    return f"messages:{conversation_id}"


@router.post("", response_model=ConversationOut, status_code=201)
def create_conversation(payload: ConversationCreate):
    #입력받은 사용자_id 체크 > 존재하는지?
    user = supabase.table('profiles').select('id').eq('id', payload.user_id).execute()
    # 있으면 - 등록 insert
    if user.data:
        result = supabase.table('conversations').insert({'user_id': str(payload.user_id), 'title': payload.title}).execute()
        return result.data[0] #등록한 사용자 1명 

    # 없으면 - 404, 사용자를 찾을 수 없습니다
    raise HTTPException(status_code=404, detail='사용자를 찾을 수 없습니다')


@router.get("", response_model=list[ConversationOut])
def list_conversation(user_id: UUID):
    # user_id 로 conversations 테이블에서 조회
    # select * from conversations where user_id = 'a505e9be-a3f0-4dc9-86fc-f3486511247c'
    result = supabase.table('conversations').select('*').eq('user_id',user_id).execute()
    return result.data  #목록조회



@router.post("/{conversation_id}/messages", response_model=MessageOut, status_code=201)
def create_message(conversation_id: UUID, payload:MessageCreate):
    # conv_id 유효성 : select conv_id from conversations where conv_id = ''
    conversation = supabase.table('conversations').select('id').eq('id', conversation_id).execute()
    # 없는 ID : return 404 
    if not conversation.data : 
        raise HTTPException(status_code=404, detail='대화를 찾을 수 없습니다.')
    
    # 있는 ID : insert into messages 
    result = supabase.table('messages').insert(
        {
            "conversation_id": str(conversation_id),
            "role": payload.role,
            "content": payload.content
        }
    ).execute()
    r.delete(_messages_cache_key(conversation_id))   # 이 줄을 추가

    return result.data[0]


@router.patch('/{conversation_id}', response_model=ConversationOut)
def update_conversation(conversation_id:UUID, payload:ConversationUpdate):
    result = supabase.table('conversations').update({'title':payload.title}).eq('id',conversation_id).execute()
    if result.data :
        return result.data[0]
    raise HTTPException(status_code=404, detail='대화를 찾을 수 없습니다.')

@router.delete('/{conversation_id}', status_code=204)
def delete_conversation(conversation_id:UUID):
    result = supabase.table('conversations').delete().eq('id',conversation_id).execute()
    if not result.data :
        raise HTTPException(status_code=404, detail='대화를 찾을 수 없습니다.')

@router.get("/{conversation_id}/messages", response_model=list[MessageOut])
def list_messages(conversation_id: UUID):
    cache_key = _messages_cache_key(conversation_id)

    cached = r.get(cache_key)
    if cached:
        return json.loads(cached)

    conversation = (
        supabase.table("conversations")
        .select("id")
        .eq("id", str(conversation_id))
        .execute()
    )
    if not conversation.data:
        raise HTTPException(status_code=404, detail="대화를 찾을 수 없습니다")

    result = (
        supabase.table("messages")
        .select("*")
        .eq("conversation_id", str(conversation_id))
        .order("created_at", desc=False)
        .execute()
    )
    r.set(cache_key, json.dumps(result.data, default=str), ex=MESSAGES_CACHE_TTL_SECONDS)
    return result.data
