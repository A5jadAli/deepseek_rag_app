from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from passlib.context import CryptContext

# SQLAlchemy setup
DATABASE_URL = "sqlite:///./test.db"  # Example database URL, adjust as needed
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base):
    """
    User model for authentication.
    
    Attributes:
        id (int): Unique identifier for the user.
        username (str): Unique username for the user.
        hashed_password (str): Hashed password for the user.
        email (str): Email address of the user.
        created_at (datetime): Timestamp when the user account was created.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def verify_password(self, plain_password: str) -> bool:
        """
        Verify a password against the hashed password in the database.
        
        Args:
            plain_password (str): The plain text password to verify.
        
        Returns:
            bool: True if the password is correct, False otherwise.
        """
        return pwd_context.verify(plain_password, self.hashed_password)

    def hash_password(self, password: str):
        """
        Hash a plain text password.
        
        Args:
            password (str): The plain text password to hash.
        
        Returns:
            None
        """
        self.hashed_password = pwd_context.hash(password)

# Create the database tables
Base.metadata.create_all(bind=engine)