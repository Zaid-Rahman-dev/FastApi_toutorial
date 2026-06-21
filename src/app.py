from fastapi import FastAPI,HTTPException
from src.schemas import PosrCreate
from src.db import Post, create_db_tables, get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from fastapi import UploadFile, File, Form, Depends
from sqlalchemy import select
from src.images import imagekit
import os 
import uuid
from uuid import UUID 



@asynccontextmanager 
async def lifespan(app: FastAPI):
    await create_db_tables()
    yield

# App starts
#     ↓
# lifespan() begins
#     ↓
# await create_db_tables()
#     ↓
# yield
#     ↓
# App starts serving requests

# When FastAPI shuts down:
# App receives shutdown signal
#     ↓
# Code after yield runs
#     ↓
# Application exits

app = FastAPI(lifespan=lifespan)



# creating a post in the database
@app.post("/posts/")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session)
):

    
    post_id = uuid.uuid4()

    extension = os.path.splitext(file.filename)[1]

    stored_filename = f"{post_id}{extension}"
    
    content = await file.read()

    try:
        upload = imagekit.files.upload(
            file=content,
            file_name=stored_filename
    )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
    )
    
    await file.close()


    post = Post(

        caption=caption,
        url=upload.url,          # URL of the file from ImageKit
        imagekit_file_id=upload.file_id,  # Store the ImageKit file ID 
        file_type=file.content_type,
        file_name=stored_filename
    )

    session.add(post)
    await session.commit()
    await session.refresh(post)

    return {
    "id": str(post.id),
    "caption": post.caption,
    "url": post.url
}


#retriving data from the database
@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts = [row[0] for row in result.fetchall()]

    posts_data = []
    for post in posts:
        posts_data.append({
            "id": str(post.id),
            "caption": post.caption,
            "url": post.url,
            "file_type": post.file_type,
            "file_name": post.file_name,
            "created_at": post.created_at.isoformat()
        })
    
    return {"posts": posts_data}


@app.delete("/posts/{post_id}")
async def delete_post(
    post_id: UUID,
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(
        select(Post).where(Post.id == post_id)
    )

    post = result.scalar_one_or_none()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    imagekit.files.delete(post.imagekit_file_id)

    await session.delete(post)
    await session.commit()

    return {
        "message": f"Post {post_id} deleted successfully"
    }






    



