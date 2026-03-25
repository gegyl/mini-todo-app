
#以下所有提到的from本质都是Python里的库或模块
# FastAPI用来创建后端应用
# HTTPException用来主动返回错误，比如“内容不能为空”
from fastapi import FastAPI, HTTPException

# FileResponse用来把文件直接返回给浏览器，比如index.html
from fastapi.responses import FileResponse

# StaticFiles用来处理静态文件,比如style.css和app.js
from fastapi.staticfiles import StaticFiles

# BaseModel用来规定前端发来的数据格式
from pydantic import BaseModel

#sqlite3是Python自带的一个模块,用来操作SQLite数据库
#用来操作SQLite数据库,SQLite和Mysql的区别就是它非常轻量化
import sqlite3

# 正式创建一个后端应用对象，所有接口都挂在这个app上
app = FastAPI()

# 数据库文件的名字叫todo.db
DB_NAME = "todo.db"


# 数据库初始化函数,启动后端时，先确保数据库和表存在
# 店开门前，先检查仓库和货架有没有搭好
def init_db():
    # 连接数据库文件todo.db
    conn = sqlite3.connect(DB_NAME)
    # 拿到一个操作数据库的“手柄”
    # 后面你查数据、插数据、删数据，都通过这个cursor
    cursor = conn.cursor()
# 如果还没有todos这张表，就创建它
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL
        )
    """)
    # 把刚刚的建表操作正式保存
    conn.commit()
    # 数据库连接用完了，关闭
    conn.close()

# 真正执行数据库初始化,第一次启动项目后，todo.db才真的出现了。
init_db()


#规定“新增待办”时，前端发来的数据必须遵循以下格式
#必须有一个字段叫text，而且它要是字符串
class TodoCreate(BaseModel):
    text: str

#告诉后端，如果有人请求/static/... 就去static文件夹里找文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 当浏览器访问首页/时，把index.html返回给它
#也就是当浏览器访问http://127.0.0.1:8000/时，后端会执行这里
# 如果有人对 / 发GET请求，就执行下面这个函数
@app.get("/")
def read_index():
    # 把static/index.html这个文件返回给浏览器
    return FileResponse("static/index.html")

#获取所有待办,这里就对应前端的fetch("/todos")
@app.get("/todos")
def get_todos():
    #连接数据库
    conn = sqlite3.connect(DB_NAME)
    #执行查询
    cursor = conn.cursor()
    #把所有待办拿回来
    cursor.execute("SELECT id, text FROM todos")
    #关闭数据库连接
    rows = cursor.fetchall()
    conn.close()
# 把数据库返回的元组格式,改成前端更容易用的字典格式
#把[(1, "buy milk")]变成[{"id": 1, "text": "buy milk"}]
    todos = [{"id": row[0], "text": row[1]} for row in rows]
    #把结果返回给前端
    return todos

# 新增待办
# 当前端要新增一条代办，后端在这里接收、检查、写数据库、再返回结果
# 如果有人对 /todos发POST请求，就执行这里
# 对应前端点击Add时发出的请求
@app.post("/todos")

# 前端发来的请求体，会按TodoCreate这个格式解析
#比例这里前端发来的就是{"text":"buy milk"}
def create_todo(todo: TodoCreate):
    # 如果内容去掉空格后还是空的，就直接报错
    if not todo.text.strip():
        raise HTTPException(status_code=400, detail="Todo text cannot be empty")
    # 连接数据库
    conn = sqlite3.connect(DB_NAME)
     # 执行查询
    cursor = conn.cursor()
      # 把代办内容插进去
    cursor.execute("INSERT INTO todos (text) VALUES (?)", (todo.text,))
    # 保存
    conn.commit()
    # 拿到刚刚插入的id
    todo_id = cursor.lastrowid
    # 关闭数据库连接
    conn.close()
    # 把刚刚新增成功的这条代办返回给前端
    return {"id": todo_id, "text": todo.text}

#删除某一条指定id的代办
@app.delete("/todos/{todo_id}")

# 从URL里把 todo_id 取出来，并当成整数用
def delete_todo(todo_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()

#如果这一行没删到，说明id不存在，则返回404
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    conn.close()
    #如果成功了就返回删除成功的消息
    return {"message": "Todo deleted successfully"}