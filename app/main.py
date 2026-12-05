# SPDX-License-Identifier: AGPL-3.0-or-later
import asyncio
import json
from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from .engine import run

ROOT=Path(__file__).parent
CATALOG=json.loads((ROOT/"catalog.json").read_text())
TOOLS={item["id"]:item for item in CATALOG}
MAX_BYTES=100*1024*1024
app=FastAPI(title="PDFUnlimited")
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
gate=asyncio.Semaphore(1)

@app.get("/")
async def home():
    return FileResponse(ROOT/"static"/"index.html")

@app.get("/api/tools")
async def catalog():
    return CATALOG

@app.post("/api/tools/{tool}")
async def process(tool:str,files:list[UploadFile]=File(...),options:str=Form("{}")):
    spec=TOOLS.get(tool)
    if not spec:
        raise HTTPException(404,"Unknown tool")
    if not 1<=len(files)<=30 or (not spec["multiple"] and len(files)!=1):
        raise HTTPException(400,"Invalid number of files")
    if tool=="compare" and len(files)!=2:
        raise HTTPException(400,"Choose exactly two PDFs")
    try:
        opts=json.loads(options)
        if not isinstance(opts,dict) or len(options)>8192:
            raise ValueError("Invalid options")
        allowed={o["key"] for o in spec["options"]}
        if not set(opts)<=allowed:
            raise ValueError("Unknown option")
        data=[];total=0
        async with gate:
            for f in files:
                ext=Path(f.filename or "").suffix.lower()
                if ext not in spec["accept"].split(","):
                    raise ValueError("Unsupported file extension")
                b=await f.read(MAX_BYTES-total+1)
                total+=len(b)
                if total>MAX_BYTES or not b:
                    raise ValueError("Empty file or total size above 100 MB")
                data.append(b)
            result,name=await asyncio.to_thread(run,tool,data,opts)
            if len(result)>250*1024*1024:
                raise ValueError("Output exceeds 250 MB")
        return Response(result,media_type="application/octet-stream",headers={"Content-Disposition":f'attachment; filename="{name}"',"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"})
    except ValueError as exc:
        raise HTTPException(400,str(exc)) from exc
    except Exception as exc:
        raise HTTPException(422,"Processing failed. Check document validity and installed dependencies.") from exc
    finally:
        for f in files:
            await f.close()
