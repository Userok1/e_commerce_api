from dotenv import load_dotenv
import os


class Setup:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            load_dotenv(".env", override=True)
        return cls._instance
    
    
    def __init__(self) -> None:
        self.JWT_TOKEN_ALGORITHM = os.getenv("JWT_TOKEN_ALGORITHM")
        self.JWT_TOKEN_PRIVATE_KEY = os.getenv("JWT_TOKEN_PRIVATE_KEY")
        self.DATABASE_URL = os.getenv("DATABASE_URL")
        self.STRIPE_PUBLIC_KEY = os.getenv("STRIPE_PUBLIC_KEY")
        self.STRIPE_PRIVATE_KEY = os.getenv("STRIPE_PRIVATE_KEY")
        

setup = Setup()