from fastapi import FastAPI
import uvicorn, time

app = FastAPI()
START = time.time()

@app.get("/health")
def health():
    return {"status":"ok","uptime": round(time.time()-START,1)}

if __name__=="__main__":
    uvicorn.run("status_endpoint:app", host="127.0.0.1", port=5058)
