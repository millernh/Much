from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from playwright.async_api import async_playwright

app = FastAPI()

# ব্লগারে যাতে ব্লক না হয় তার জন্য পারমিশন
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/get-video")
async def get_video(tmdb_id: str):
    # যে সাইট থেকে মুভি আনবেন তার লিংক (যেমন: vidsrc)
    target_url = f"https://vidsrc.to/embed/movie/{tmdb_id}"
    video_url = None

    async with async_playwright() as p:
        # একটি অদৃশ্য ব্রাউজার ওপেন হবে
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # নেটওয়ার্ক মনিটর করে আসল ভিডিও লিংক ধরা
        async def handle_request(route, request):
            nonlocal video_url
            if ".m3u8" in request.url or ".mp4" in request.url:
                video_url = request.url
            await route.continue_()

        await page.route("**/*", handle_request)
        
        # থার্ড-পার্টি সাইটে ভিজিট করা
        try:
            await page.goto(target_url, timeout=15000)
        except:
            pass 
            
        await browser.close()

    if video_url:
        return {"success": True, "url": video_url}
    else:
        return {"success": False, "message": "Video link not found"}