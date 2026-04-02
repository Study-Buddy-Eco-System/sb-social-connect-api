import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.dependencies import get_current_user_id
from app.schemas.connect import (
    ActionResponse,
    CallCreate,
    CallItem,
    CommentCreate,
    ConnectOverview,
    FeedComment,
    FeedPost,
    MeetingCreate,
    MeetingItem,
    PostCreate,
    ReelCreate,
    ReelItem,
    StoryCreate,
    StoryItem,
)

router = APIRouter(prefix='/connect', tags=['connect'])

_posts: list[FeedPost] = []
_reels: list[ReelItem] = []
_stories: list[StoryItem] = []
_meetings: list[MeetingItem] = []
_calls: list[CallItem] = []
_followers: dict[str, list[str]] = {}
_subscriptions: dict[str, list[str]] = {}


def _user_name(user_id: uuid.UUID) -> str:
    return f'Student-{str(user_id)[:8]}'


def _seed_if_empty() -> None:
    if _posts:
        return

    seed_user = uuid.uuid4()
    post_id = str(uuid.uuid4())
    _posts.append(
        FeedPost(
            id=post_id,
            author_id=str(seed_user),
            author_name='Campus Mentor',
            content='Friday group revision at 7:00 PM. Drop your toughest topics in comments.',
            media_url=None,
            like_count=6,
            share_count=2,
            created_at=datetime.now(UTC) - timedelta(hours=2),
            comments=[],
        )
    )
    _reels.append(
        ReelItem(
            id=str(uuid.uuid4()),
            author_id=str(seed_user),
            author_name='Campus Mentor',
            caption='Quick trick to solve differential equations in 40 seconds.',
            media_url='https://example.com/reel/diff-eq',
            created_at=datetime.now(UTC) - timedelta(hours=1),
        )
    )
    _stories.append(
        StoryItem(
            id=str(uuid.uuid4()),
            author_id=str(seed_user),
            author_name='Campus Mentor',
            text='Live doubt call starts in 10 mins.',
            media_url=None,
            expires_at=datetime.now(UTC) + timedelta(hours=10),
        )
    )


@router.get('/overview', response_model=ConnectOverview)
async def get_overview(_: uuid.UUID = Depends(get_current_user_id)) -> ConnectOverview:
    _seed_if_empty()
    active_stories = [story for story in _stories if story.expires_at > datetime.now(UTC)]
    return ConnectOverview(
        posts=list(reversed(_posts)),
        reels=list(reversed(_reels)),
        stories=list(reversed(active_stories)),
        meetings=sorted(_meetings, key=lambda item: item.starts_at),
        calls=sorted(_calls, key=lambda item: item.starts_at),
        followers=_followers,
        subscriptions=_subscriptions,
    )


@router.post('/posts', response_model=FeedPost, status_code=status.HTTP_201_CREATED)
async def create_post(data: PostCreate, user_id: uuid.UUID = Depends(get_current_user_id)) -> FeedPost:
    post = FeedPost(
        id=str(uuid.uuid4()),
        author_id=str(user_id),
        author_name=_user_name(user_id),
        content=data.content,
        media_url=data.media_url,
        like_count=0,
        share_count=0,
        created_at=datetime.now(UTC),
        comments=[],
    )
    _posts.append(post)
    return post


@router.post('/posts/{post_id}/comments', response_model=FeedComment, status_code=status.HTTP_201_CREATED)
async def add_comment(
    post_id: str,
    data: CommentCreate,
    user_id: uuid.UUID = Depends(get_current_user_id),
) -> FeedComment:
    for index, post in enumerate(_posts):
        if post.id != post_id:
            continue

        comment = FeedComment(
            id=str(uuid.uuid4()),
            post_id=post_id,
            author_id=str(user_id),
            author_name=_user_name(user_id),
            content=data.content,
            created_at=datetime.now(UTC),
        )
        updated = post.model_copy(update={'comments': [*post.comments, comment]})
        _posts[index] = updated
        return comment

    raise HTTPException(status_code=404, detail='Post not found')


@router.post('/posts/{post_id}/react', response_model=ActionResponse)
async def react_to_post(
    post_id: str,
    kind: str = Query('like'),
    _: uuid.UUID = Depends(get_current_user_id),
) -> ActionResponse:
    if kind != 'like':
        raise HTTPException(status_code=400, detail='Only like reaction is supported currently')

    for index, post in enumerate(_posts):
        if post.id != post_id:
            continue
        updated = post.model_copy(update={'like_count': post.like_count + 1})
        _posts[index] = updated
        return ActionResponse(message='Post liked')

    raise HTTPException(status_code=404, detail='Post not found')


@router.post('/posts/{post_id}/share', response_model=ActionResponse)
async def share_post(post_id: str, _: uuid.UUID = Depends(get_current_user_id)) -> ActionResponse:
    for index, post in enumerate(_posts):
        if post.id != post_id:
            continue
        updated = post.model_copy(update={'share_count': post.share_count + 1})
        _posts[index] = updated
        return ActionResponse(message='Post shared')

    raise HTTPException(status_code=404, detail='Post not found')


@router.post('/profiles/{target_user_id}/follow', response_model=ActionResponse)
async def follow_profile(target_user_id: uuid.UUID, user_id: uuid.UUID = Depends(get_current_user_id)) -> ActionResponse:
    target = str(target_user_id)
    follower = str(user_id)
    _followers.setdefault(target, [])
    if follower not in _followers[target]:
        _followers[target].append(follower)
    return ActionResponse(message='Followed successfully')


@router.post('/profiles/{target_user_id}/subscribe', response_model=ActionResponse)
async def subscribe_profile(target_user_id: uuid.UUID, user_id: uuid.UUID = Depends(get_current_user_id)) -> ActionResponse:
    target = str(target_user_id)
    subscriber = str(user_id)
    _subscriptions.setdefault(target, [])
    if subscriber not in _subscriptions[target]:
        _subscriptions[target].append(subscriber)
    return ActionResponse(message='Subscribed successfully')


@router.post('/reels', response_model=ReelItem, status_code=status.HTTP_201_CREATED)
async def create_reel(data: ReelCreate, user_id: uuid.UUID = Depends(get_current_user_id)) -> ReelItem:
    reel = ReelItem(
        id=str(uuid.uuid4()),
        author_id=str(user_id),
        author_name=_user_name(user_id),
        caption=data.caption,
        media_url=data.media_url,
        created_at=datetime.now(UTC),
    )
    _reels.append(reel)
    return reel


@router.post('/stories', response_model=StoryItem, status_code=status.HTTP_201_CREATED)
async def create_story(data: StoryCreate, user_id: uuid.UUID = Depends(get_current_user_id)) -> StoryItem:
    story = StoryItem(
        id=str(uuid.uuid4()),
        author_id=str(user_id),
        author_name=_user_name(user_id),
        text=data.text,
        media_url=data.media_url,
        expires_at=datetime.now(UTC) + timedelta(hours=data.expires_in_hours),
    )
    _stories.append(story)
    return story


@router.post('/meetings', response_model=MeetingItem, status_code=status.HTTP_201_CREATED)
async def create_meeting(data: MeetingCreate, user_id: uuid.UUID = Depends(get_current_user_id)) -> MeetingItem:
    meeting_id = str(uuid.uuid4())
    meeting = MeetingItem(
        id=meeting_id,
        host_id=str(user_id),
        host_name=_user_name(user_id),
        title=data.title,
        agenda=data.agenda,
        starts_at=data.starts_at,
        duration_minutes=data.duration_minutes,
        meeting_link=f'https://studybuddy.app/meet/{meeting_id}',
    )
    _meetings.append(meeting)
    return meeting


@router.post('/calls', response_model=CallItem, status_code=status.HTTP_201_CREATED)
async def schedule_call(data: CallCreate, user_id: uuid.UUID = Depends(get_current_user_id)) -> CallItem:
    call_id = str(uuid.uuid4())
    call = CallItem(
        id=call_id,
        host_id=str(user_id),
        host_name=_user_name(user_id),
        topic=data.topic,
        starts_at=data.starts_at,
        call_link=f'https://studybuddy.app/call/{call_id}',
    )
    _calls.append(call)
    return call
