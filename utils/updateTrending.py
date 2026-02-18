from database import Database
import json
from utils.askAi import getTrending

db = Database()

# db.trending.insert_one(document={'_id':1, "t1": 0, "t2" : 0, "t3": 0})
# print(db.trending.find_one(filter={'_id':1}))

def update():
    try:
        headlines = ""
        ids_to_query = []
        oldt10 = db.trending.find_one({'_id': 1})
        for ids in oldt10.values():
            ids_to_query.append(ids)
        query = {"_id": {"$in": ids_to_query}}
        documents = db.article.find(query)
        for article in documents:
            headlines += f"{article['_id']}:{article['title']},"
        articles = db.getLatestArticles(20)
        
        for article in articles:
            headlines += f"{article['_id']}:{article['title']},"
        Top10 = getTrending(headlines)
        
        print(Top10['t1'])
        jsData = Top10
        t1,t2,t3,t4,t5,t6,t7,t8,t9,t10 = None,None,None,None,None,None,None,None,None,None
        try:
            t1 = int(jsData['t1'])
            t2 = int(jsData['t2'])
            t3 = int(jsData['t3'])
            t4 = int(jsData['t4'])
            t5 = int(jsData['t5'])
            t6 = int(jsData['t6'])
            t7 = int(jsData['t7'])
            t8 = int(jsData['t8'])
            t9 = int(jsData['t9'])
            t10= int(jsData['t10'])
            
        except:pass
        
        if not all((t1,t2,t3,t4,t5,t6,t7,t8,t9,t10)):
            return
        db.trending.update_one(filter={'_id': 1}, update={'$set': {"t1": t1, "t2": t2, "t3": t3,"t4": t4, "t5": t5, "t6": t6,"t7": t7, "t8": t8, "t9": t9, "t10": t10 }})
        # print(db.trending.find_one(filter={'_id':1}))
        
    except Exception as err:
        print(f"ERROR update trending: {err}")
        
        
        

