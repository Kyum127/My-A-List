from pymongo import MongoClient

def conectar_mongodb():
    MONGO_URI = "mongodb+srv://prueba:bananacat1@clusterprueba.dhaaqfr.mongodb.net/?retryWrites=true&w=majority&appName=ClusterPrueba"
    try:
        cliente = MongoClient(MONGO_URI)
        db = cliente["DramaList"]
        print("Conexión exitosa a MongoDB Atlas")
        return db
    except Exception as e:
        print("Error al conectar a MongoDB:", e)
        return None
 
db = conectar_mongodb()

if db is not None:
    col_series = db["series"]
    col_usuarios = db["usuarios"]
else:
    col_series = None
    col_usuarios = None
    print("No se pudo conectar a la base de datos. Las colecciones están vacías.")

