import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    content: str = Field(..., min_length=2, max_length=2000)
    media_url: str | None = None


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=600)


class ReelCreate(BaseModel):
    caption: str = Field(..., min_length=1, max_length=240)
    media_url: str = Field(..., min_length=5)


class StoryCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=280)
    media_url: str | None = None
    expires_in_hours: int = Field(default=24, ge=1, le=48)


class MeetingCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=120)
    agenda: str = Field(..., min_length=3, max_length=600)
    starts_at: datetime
    duration_minutes: int = Field(default=45, ge=15, le=240)


class CallCreate(BaseModel):
    topic: str = Field(..., min_length=3, max_length=120)
    starts_at: datetime


class FeedComment(BaseModel):
    id: str
    post_id: str
    author_id: str
    author_name: str
    content: str
    created_at: datetime


class FeedPost(BaseModel):
    id: str
    author_id: str
    author_name: str
    content: str
    media_url: str | None
    like_count: int
    share_count: int
    created_at: datetime
    comments: list[FeedComment]


class ReelItem(BaseModel):
    id: str
    author_id: str
    author_name: str
    caption: str
    media_url: str
    created_at: datetime


class StoryItem(BaseModel):
    id: str
    author_id: str
    author_name: str
    text: str
    media_url: str | None
    expires_at: datetime


class MeetingItem(BaseModel):
    id: str
    host_id: str
    host_name: str
    title: str
    agenda: str
    starts_at: datetime
    duration_minutes: int
    meeting_link: str


class CallItem(BaseModel):
    id: str
    host_id: str
    host_name: str
    topic: str
    starts_at: datetime
    call_link: str


class ConnectOverview(BaseModel):
    posts: list[FeedPost]
    reels: list[ReelItem]
    stories: list[StoryItem]
    meetings: list[MeetingItem]
    calls: list[CallItem]
    followers: dict[str, list[str]]
    subscriptions: dict[str, list[str]]


class ActionResponse(BaseModel):
    message: str


class FollowAction(BaseModel):
    target_user_id: uuid.UUID
