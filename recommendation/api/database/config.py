import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

def get_safe_db_url(raw_url: str):
    if not raw_url:
        return None
        
    from urllib.parse import urlsplit, unquote, parse_qs
    from sqlalchemy.engine.url import URL
    
    try:
        s = urlsplit(raw_url)
        r = s.netloc
        if not r or '@' not in r:
            return raw_url
            
        last_at = r.rfind('@')
        auth = r[:last_at]
        host_port = r[last_at+1:]
        
        u, p = auth.split(':', 1) if ':' in auth else (auth, "")
        
        if ':' in host_port:
            h, port_str = host_port.split(':', 1)
            port = int(port_str)
        else:
            h, port = host_port, None
            
        return URL.create(
            drivername=s.scheme,
            username=unquote(u),
            password=unquote(p),
            host=h,
            port=port,
            database=s.path.lstrip('/') if s.path else None,
            query={k: v[0] if len(v) == 1 else tuple(v) for k, v in parse_qs(s.query).items()}
        )
    except Exception:
        return raw_url

RAW_DATABASE_URL = os.getenv("DATABASE_URL")
SAFE_DATABASE_URL = get_safe_db_url(RAW_DATABASE_URL)

try:
    if SAFE_DATABASE_URL:
        engine = create_engine(SAFE_DATABASE_URL, pool_pre_ping=True)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    else:
        engine = None
        SessionLocal = None
except Exception as e:
    engine = None
    SessionLocal = None

Base = declarative_base()

from fastapi import HTTPException

def get_db():
    if not SessionLocal:
        raise HTTPException(status_code=503, detail="Database is not configured. Set DATABASE_URL.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
