from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
import requests
import json
import os

app = FastAPI(title="Spinny PAN Lookup API")

SPINNY_URL = "https://api.spinny.com/v3/api/vehicle/full-pan-details/"

# ⭐ TUMHARI ID / DETAILS
DEVELOPER = "@heart_of_public"
OWNER = "Frenix"
SPECIAL_ID = "heart_of_public"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Mobile Safari/537.36",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "Content-Type": "application/json",
    "sec-ch-ua-platform": '"Android"',
    "sec-ch-ua": '"Chromium";v="152", "Not?A_Brand";v="24", "Google Chrome";v="152"',
    "anonymous-id": "805084276.1789365900",
    "sec-ch-ua-mobile": "?1",
    "platform": "mweb_android",
    "origin": "https://www.spinny.com",
    "sec-fetch-site": "same-site",
    "sec-fetch-mode": "cors",
    "sec-fetch-dest": "empty",
    "referer": "https://www.spinny.com/",
    "accept-language": "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
    "priority": "u=1, i",
    "Cookie": "_ga=GA1.1.1077424106.1795082890; utm_source=direct; _fbp=fb.1.1795082893649.389632010884142522; csrftoken=xbaF36x40hsTktFVujwAdNDaAXRWaYhKglQGcEWUVjcmZfZ2gtASkAlOkkOUEzb6; sessionid=fwn0dw82ukxpyu3su0fgiytrc3m29a48; ph_phc_wUegpqqmpzNQA8MJRqBykSidHtZvtViiPaK2nPiFvzYT_posthog=%7B%22%24device_id%22%3A%2201a1f347-3bf5-7afe-9640-9f4af06c9813%22%2C%22distinct_id%22%3A%2261ec3da3-92ab-47a8-97b8-5a276f7f9745%22%2C%22%24sesid%22%3A%5B1795083364182%2C%2201a1f347-3c3f-752b-bc50-4e21f5b31823%22%2C1795082894376%5D%2C%22%24epp%22%3Atrue%2C%22%24initial_person_info%22%3A%7B%22r%22%3A%22%24direct%22%2C%22u%22%3A%22https%3A%2F%2Fwww.spinny.com%2F%22%7D%2C%22%24user_state%22%3A%22identified%22%7D; _ga_WQREN8TJ7R=GS2.1.s1795082889$o1$g1$t1795083366$j46$l0$h0"
}

@app.get("/")
def root():
    return {
        "app": "Spinny PAN Lookup API",
        "developer": DEVELOPER,
        "owner": OWNER,
        "special_id": SPECIAL_ID,
        "usage": "/pan?pan_number=BQNPA4960M",
        "docs": "/docs"
    }

@app.get("/pan")
def pan_lookup(pan_number: str = Query(..., min_length=10, max_length=10)):
    pan_number = pan_number.strip().upper()
    if len(pan_number) != 10:
        raise HTTPException(status_code=400, detail="PAN must be 10 characters")
    try:
        params = {"pan_number": pan_number, "source": "used-car-loans"}
        response = requests.post(SPINNY_URL, params=params, data=json.dumps({}), headers=HEADERS, timeout=30)
        if response.status_code == 200:
            data = response.json()
            return JSONResponse(content={
                "success": True,
                "pan_number": pan_number,
                "developer": DEVELOPER,
                "owner": OWNER,
                "special_id": SPECIAL_ID,
                "data": data
            })
        return JSONResponse(status_code=response.status_code, content={
            "success": False,
            "developer": DEVELOPER,
            "special_id": SPECIAL_ID,
            "error": f"Spinny API returned {response.status_code}",
            "raw": response.text[:500]
        })
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Spinny API timeout")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
