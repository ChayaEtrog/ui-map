from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Graph(Base):
    __tablename__ = 'graphs'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    data = Column(String)  # JSON or serialized graph data

class Node(Base):
    __tablename__ = 'nodes'
    
    id = Column(Integer, primary_key=True, index=True)
    graph_id = Column(Integer, ForeignKey('graphs.id'))
    label = Column(String)
    properties = Column(String)  # JSON or serialized properties

class Edge(Base):
    __tablename__ = 'edges'
    
    id = Column(Integer, primary_key=True, index=True)
    graph_id = Column(Integer, ForeignKey('graphs.id'))
    source_id = Column(Integer, ForeignKey('nodes.id'))
    target_id = Column(Integer, ForeignKey('nodes.id'))
    relationship = Column(String)

DATABASE_URL = "sqlite:///./test.db"  # Update with your database URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)