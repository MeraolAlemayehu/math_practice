#!/usr/bin/env python3

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import uuid
from urllib.parse import parse_qs, urlparse
from datetime import datetime

DATA_FILE = "data.json"


# ---------------- CORE DB ----------------

def load():
    if not os.path.exists(DATA_FILE):
        return {"pages": {}, "events": [], "index": {}, "version": 1}

    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {"pages": {}, "events": [], "index": {}, "version": 1}


def save(db):
    db["version"] += 1
    with open(DATA_FILE, "w") as f:
        json.dump(db, f, indent=4)


def event(db, type_, payload):
    db["events"].append({
        "id": str(uuid.uuid4()),
        "type": type_,
        "payload": payload,
        "time": str(datetime.now())
    })


# ---------------- INDEX ENGINE ----------------

def index_text(db, page_id, text):
    words = text.lower().split()

    for w in words:
        if w not in db["index"]:
            db["index"][w] = []
        if page_id not in db["index"][w]:
            db["index"][w].append(page_id)


def search(db, q):
    words = q.lower().split()
    res = set()

    for w in words:
        if w in db["index"]:
            res.update(db["index"][w])

    return list(res)


# ---------------- PAGE ENGINE ----------------

def create_page(title):
    db = load()
    pid = str(uuid.uuid4())

    db["pages"][pid] = {
        "title": title,
        "blocks": []
    }

    index_text(db, pid, title)
    event(db, "create_page", {"id": pid})

    save(db)


def add_block(page_id, text):
    db = load()

    bid = str(uuid.uuid4())

    db["pages"][page_id]["blocks"].append({
        "id": bid,
        "type": "text",
        "content": text
    })

    index_text(db, page_id, text)
    event(db, "add_block", {"page": page_id, "block": bid})

    save(db)


def update_block(page_id, block_id, content):
    db = load()

    for b in db["pages"][page_id]["blocks"]:
        if b["id"] == block_id:
            b["content"] = content
            break

    event(db, "update_block", {"page": page_id, "block": block_id})
    save(db)


def delete_block(page_id, block_id):
    db = load()

    db["pages"][page_id]["blocks"] = [
        b for b in db["pages"][page_id]["blocks"]
        if b["id"] != block_id
    ]

    event(db, "delete_block", {"page": page_id, "block": block_id})
    save(db)


def move_block(page_id, block_id, direction):
    db = load()
    blocks = db["pages"][page_id]["blocks"]

    idx = next(i for i,b in enumerate(blocks) if b["id"] == block_id)

    if direction == "up" and idx > 0:
        blocks[idx], blocks[idx-1] = blocks[idx-1], blocks[idx]

    if direction == "down" and idx < len(blocks)-1:
        blocks[idx], blocks[idx+1] = blocks[idx+1], blocks[idx]

    event(db, "move_block", {"block": block_id, "dir": direction})
    save(db)


# ---------------- UI ENGINE ----------------

def render_page(db, page_id):
    page = db["pages"][page_id]

    blocks = ""

    for b in page["blocks"]:
        blocks += f"""
        <div class="block">
            <button onclick="move('{page_id}','{b['id']}','up')">↑</button>
            <button onclick="move('{page_id}','{b['id']}','down')">↓</button>

            <div contenteditable="true"
                 oninput="update('{page_id}','{b['id']}',this.innerText)"
                 class="editable">
                {b['content']}
            </div>

            <button onclick="del('{page_id}','{b['id']}')">x</button>
        </div>
        """

    return f"""
    <html>
    <head>
        <style>
            body {{
                font-family: Arial;
                max-width: 800px;
                margin: auto;
            }}

            .block {{
                display:flex;
                gap:10px;
                margin:10px 0;
            }}

            .editable {{
                flex:1;
                padding:8px;
                border:1px solid #ddd;
                min-height:20px;
            }}

            button {{
                cursor:pointer;
            }}

            #cmd {{
                position:fixed;
                bottom:10px;
                left:50%;
                transform:translateX(-50%);
                width:300px;
            }}
        </style>
    </head>

    <body>

        <h1>{page['title']}</h1>

        <button onclick="add('{page_id}')">+ Block</button>

        <hr>

        {blocks}

        <input id="cmd" placeholder="Type / for commands">

        <script>

        async function post(url,data){{
            await fetch(url,{{
                method:'POST',
                headers:{{'Content-Type':'application/x-www-form-urlencoded'}},
                body:new URLSearchParams(data)
            }});
        }}

        function update(p,b,c){{
            post('/update',{{page_id:p,block_id:b,content:c}})
        }}

        function del(p,b){{
            post('/delete',{{page_id:p,block_id:b}})
            location.reload()
        }}

        function add(p){{
            post('/add',{{page_id:p}})
            location.reload()
        }}

        function move(p,b,d){{
            post('/move',{{page_id:p,block_id:b,dir:d}})
            location.reload()
        }}

        // COMMAND PALETTE ( / )
        document.getElementById('cmd').addEventListener('keydown',e=>{{
            if(e.key==='/'){{
                e.target.value='/'
            }}

            if(e.key==='Enter'){{
                let v=e.target.value

                if(v==='/search'){{
                    alert('Search feature not implemented UI-only demo')
                }}

                if(v==='/events'){{
                    alert('Check data.json events log')
                }}

                e.target.value=''
            }}
        }})

        </script>

    </body>
    </html>
    """


def home():
    db = load()

    pages = ""
    for pid,p in db["pages"].items():
        pages += f'<li><a href="/page?id={pid}">{p["title"]}</a></li>'

    return f"""
    <html>
    <body style="font-family:Arial; max-width:800px; margin:auto;">

    <h1>LEVEL 5 NOTION CORE ENGINE</h1>

    <form method="POST" action="/create">
        <input name="title" placeholder="New page">
        <button>Create</button>
    </form>

    <hr>

    <ul>{pages}</ul>

    <p>Commands: /search /events</p>

    </body>
    </html>
    """


# ---------------- SERVER ----------------

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        db = load()
        q = urlparse(self.path)

        if q.path == "/":
            self.respond(home())

        elif q.path == "/page":
            pid = parse_qs(q.query)["id"][0]
            self.respond(render_page(db,pid))

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        body = self.rfile.read(length).decode()
        f = parse_qs(body)

        if self.path == "/create":
            create_page(f["title"][0])

        elif self.path == "/add":
            add_block(f["page_id"][0], "text")

        elif self.path == "/update":
            update_block(f["page_id"][0], f["block_id"][0], f["content"][0])

        elif self.path == "/delete":
            delete_block(f["page_id"][0], f["block_id"][0])

        elif self.path == "/move":
            move_block(f["page_id"][0], f["block_id"][0], f["dir"][0])

        self.redirect("/")

    def respond(self,html):
        self.send_response(200)
        self.send_header("Content-type","text/html")
        self.end_headers()
        self.wfile.write(html.encode())

    def redirect(self,path):
        self.send_response(302)
        self.send_header("Location",path)
        self.end_headers()


def run():
    print("LEVEL 5 Notion Engine running http://127.0.0.1:8000")
    HTTPServer(("127.0.0.1",8000),Handler).serve_forever()


if __name__=="__main__":
    run()

    print("Done")