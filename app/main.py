from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import shutil
import os

from . import database, schemas, auth, rag

# Create the SQLite tables
database.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="RAG Backend System")

# Ensure the upload directory exists
os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)

@app.post("/register", response_model=schemas.UserCreate)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(database.User).filter(database.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = database.User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return user

@app.post("/login", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(database.User).filter(database.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = auth.timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...), 
    current_user: database.User = Depends(auth.get_current_user)
):
    if not file.filename.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are allowed.")

    # Save file to disk
    file_path = f"uploads/{current_user.id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
        
    # Process and store in VectorDB
    try:
        rag.process_and_store_document(file_path, file.filename, current_user.id)
    except Exception as e:
        # Clean up the file if it failed
        os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
    
    # Remove the temporary file from disk
    os.remove(file_path)
    
    return {"message": f"Successfully uploaded and processed {file.filename}"}

@app.post("/chat")
async def chat(
    request: schemas.QueryRequest, 
    current_user: database.User = Depends(auth.get_current_user)
):
    try:
        answer = rag.query_documents(request.question, current_user.id)
        return {"question": request.question, "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))