from providers import QdrantDBProvider
from vectordb import VectorDBEnums
from controllers import BaseController

class VectorDBProviderFactory:
    def __init__(self,config : dict):
        self.config = config
        
    def create(self,provider:str):

        if provider == VectorDBEnums.VectorDBEnums.value :
            db_path = self.BaseController.get_database_path(dn_name = self.config.VECTOR_DB_PATH)
            
            return QdrantDBProvider(
                distance_method = self.config.VECTOR_DB_DISTANCE_METHOD,
                db_path = db_path
            )