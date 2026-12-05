import json
from io import BytesIO
import zipfile
import pymupdf as pdf
import pytest
from app.engine import run
from app.main import app,TOOLS
from fastapi.testclient import TestClient

def sample(text="Hello private world",n=3):
    with pdf.open() as doc:
        for i in range(n):
            doc.new_page().insert_text((50,50),f"{text} {i+1}")
        return doc.tobytes()

def count(data):
    with pdf.open(stream=data,filetype="pdf") as doc:
        return len(doc)

@pytest.mark.parametrize("tool,opts,expected",[
    ("extract",{"pages":"3,1"},2),("remove",{"pages":"1"},2),
    ("organize",{"pages":"3,2,1,1"},4),("duplicate",{"pages":"1"},4),
    ("rotate",{"angle":"90"},3),("crop",{"margin":"20"},3),
    ("compress",{},3),("repair",{},3),("watermark",{"text":"TEST"},3),
    ("number",{},3),("edit",{"text":"New"},3),("sign",{"text":"Name"},3),
    ("flatten",{"dpi":"72"},3)
])
def test_pdf(tool,opts,expected):
    data,name=run(tool,[sample()],opts)
    assert name.endswith(".pdf") and count(data)==expected

def test_merge_split():
    data,_=run("merge",[sample(),sample(n=2)],{})
    assert count(data)==5
    data,_=run("split",[sample()],{})
    with zipfile.ZipFile(BytesIO(data)) as z:
        assert len(z.namelist())==3
        assert all(count(z.read(name))==1 for name in z.namelist())

def test_password_redaction():
    source=sample()
    enc,_=run("protect",[source],{"password":"secret"})
    with pdf.open(stream=enc,filetype="pdf") as doc:
        assert doc.needs_pass
    with pytest.raises(ValueError):
        run("unlock",[enc],{"password":"wrong"})
    unlocked,_=run("unlock",[enc],{"password":"secret"})
    assert count(unlocked)==3
    redacted,_=run("redact",[source],{"text":"private"})
    with pdf.open(stream=redacted,filetype="pdf") as doc:
        assert all("private" not in p.get_text() for p in doc)

@pytest.mark.parametrize("tool,ext",[("pdf-text","txt"),("pdf-markdown","md"),("pdf-word","docx"),("pdf-excel","xlsx"),("pdf-ppt","pptx"),("pdf-jpg","zip"),("forms","json")])
def test_exports(tool,ext):
    data,name=run(tool,[sample()],{})
    assert data and name.endswith(ext)

def test_compare():
    data,_=run("compare",[sample("A"),sample("B")],{})
    assert b"-A 1" in data and b"+B 1" in data

def test_api():
    c=TestClient(app)
    assert c.get("/").status_code==200
    assert len(c.get("/api/tools").json())==len(TOOLS)
    r=c.post("/api/tools/extract",files={"files":("file.pdf",sample(),"application/pdf")},data={"options":json.dumps({"pages":"2"})})
    assert r.status_code==200 and count(r.content)==1
    assert c.post("/api/tools/extract",files={"files":("file.pdf",sample())},data={"options":"[]"}).status_code==400
