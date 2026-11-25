from flask import Flask, request, redirect, url_for, flash, render_template
import sqlite3, os, random
from datetime import date, datetime

app=Flask(__name__)
app.secret_key=os.environ.get("SECRET_KEY","change-this-secret-before-deployment")
DB=os.path.join(os.path.dirname(__file__),"smart_learn.db")

QUIZ=[
("Python","Which keyword defines a function?",["func","def","function","define"],"def","Python uses def to define a function."),
("Python","Which type stores key-value pairs?",["list","tuple","dictionary","set"],"dictionary","A dictionary maps keys to values."),
("Java","What is the usual Java entry-point method?",["start()","run()","main()","init()"],"main()","The JVM starts a standard application through main()."),
("Networks","Which protocol secures web traffic with TLS?",["HTTP","HTTPS","FTP","SMTP"],"HTTPS","HTTPS is HTTP protected by TLS."),
("AI","Machine learning is:",["A database","A subset of AI that learns patterns from data","An OS","A cable"],"A subset of AI that learns patterns from data","Machine learning learns patterns from examples."),
("C","Which symbol ends most C statements?",[":",";","#","."],";","Most C statements end with a semicolon."),
("HTML","Which tag creates the largest standard heading?",["<h6>","<head>","<h1>","<title>"],"<h1>","h1 is the highest-level HTML heading."),
("Database","Which SQL command retrieves records?",["GET","OPEN","SELECT","FETCH ALL"],"SELECT","SELECT retrieves rows from tables.")
]
KB={
"python":"Python is a high-level, interpreted language with readable syntax. Example: print('Hello') displays text. Variables store values and functions group reusable statements.",
"java":"Java is an object-oriented language. Source code compiles to bytecode that runs on the Java Virtual Machine (JVM). A class is a blueprint for objects.",
"artificial intelligence":"Artificial Intelligence builds systems that perform tasks associated with human intelligence, such as learning, reasoning, perception and language understanding.",
"machine learning":"Machine Learning is a subset of AI. It uses data to learn patterns and make predictions instead of explicitly programming every rule.",
"html":"HTML means HyperText Markup Language. It structures web pages using elements such as h1, p, a, img, form and table.",
"database":"A database is an organised collection of data. Relational databases store data in tables; SQL creates, reads, updates and deletes records.",
"computer networks":"A computer network connects devices to exchange data and share resources. Topics include IP addresses, routers, switches, DNS and TCP/IP.",
"operating system":"An operating system manages hardware and software resources, including processes, memory, files, devices and user interaction."
}
VIVA=[
("What is Artificial Intelligence?",["intelligence","machine","human"]),
("Explain the difference between AI and Machine Learning.",["subset","data","machine learning","ai"]),
("What is a database?",["store","data","organ","retriev"]),
("What is an algorithm?",["step","procedure","solve","problem"]),
("What is the purpose of HTML?",["structure","web","page","markup"])
]
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 with db() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS subjects(id INTEGER PRIMARY KEY,name TEXT,marks INTEGER,difficulty INTEGER,exam_date TEXT,topics TEXT);
  CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY,day TEXT,start TEXT,end TEXT,subject TEXT,kind TEXT,room TEXT);
  CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY,name TEXT,role TEXT,class_name TEXT,day TEXT,status TEXT,marked TEXT);
  CREATE TABLE IF NOT EXISTS quiz_results(id INTEGER PRIMARY KEY,score INTEGER,total INTEGER,created TEXT);
  CREATE TABLE IF NOT EXISTS viva_results(id INTEGER PRIMARY KEY,score INTEGER,total INTEGER,created TEXT);
  """)
  if c.execute("SELECT COUNT(*) FROM slots").fetchone()[0]==0:
   c.executemany("INSERT INTO slots(day,start,end,subject,kind,room) VALUES(?,?,?,?,?,?)",[
   ("Monday","09:00","10:00","Python","Lecture","Lab 1"),("Monday","10:15","11:00","Networks","Study","Library"),
   ("Tuesday","09:00","10:00","Java","Practical","Lab 2"),("Wednesday","11:00","12:00","Artificial Intelligence","Study","Library")])
@app.route("/")
def home():
 with db() as c:
  subjects=c.execute("SELECT * FROM subjects").fetchall()
  q=c.execute("SELECT COUNT(*) n,COALESCE(AVG(score*100.0/total),0) avg FROM quiz_results").fetchone()
  v=c.execute("SELECT COUNT(*) n FROM viva_results").fetchone()
  a=c.execute("SELECT COUNT(*) n FROM attendance WHERE day=?",(date.today().isoformat(),)).fetchone()
  slots=c.execute("SELECT * FROM slots ORDER BY CASE day WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END,start LIMIT 6").fetchall()
 return render_template("home.html",subjects=subjects,q=q,v=v,a=a,slots=slots,today=date.today().strftime("%A, %d %b %Y"))
@app.route("/teacher",methods=["GET","POST"])
def teacher():
 answer=""; question=""
 if request.method=="POST":
  question=request.form.get("question","").strip(); low=question.lower()
  answer=next((v for k,v in KB.items() if k in low),"I don't have a prepared offline explanation for that question yet. Try Python, Java, AI, Machine Learning, HTML, Database, Computer Networks or Operating System. Connect a local LLM or AI API for open-ended generative teaching.")
  if any(x in low for x in ["hello","hi","vanakkam"]): answer="Vanakkam! Ask me about Python, Java, AI, HTML, databases, networking or operating systems."
 return render_template("teacher.html",question=question,answer=answer)
@app.route("/quiz",methods=["GET","POST"])
def quiz():
 if request.method=="POST":
  ids=request.form.getlist("qid"); review=[]; score=0
  for x in ids:
   item=QUIZ[int(x)]; chosen=request.form.get("q"+x,""); ok=chosen==item[3]; score+=ok
   review.append((item[1],chosen or "Not answered",item[3],item[4],ok))
  with db() as c:c.execute("INSERT INTO quiz_results(score,total,created) VALUES(?,?,?)",(score,len(ids),datetime.now().isoformat(timespec="minutes")))
  return render_template("result.html",score=score,total=len(ids),review=review,kind="Quiz")
 pool=list(range(len(QUIZ))); random.shuffle(pool); ids=pool[:5]
 return render_template("quiz.html",items=[(i,QUIZ[i]) for i in ids])
@app.route("/viva",methods=["GET","POST"])
def viva():
 if request.method=="POST":
  answers=[]; score=0
  for i,(question,keys) in enumerate(VIVA):
   ans=request.form.get("a"+str(i),"").lower(); mark=int(sum(k in ans for k in keys)>=2); score+=mark; answers.append((question,ans or "Not answered",mark))
  with db() as c:c.execute("INSERT INTO viva_results(score,total,created) VALUES(?,?,?)",(score,len(VIVA),datetime.now().isoformat(timespec="minutes")))
  return render_template("viva_result.html",score=score,total=len(VIVA),answers=answers)
 return render_template("viva.html",questions=VIVA)
@app.route("/planner",methods=["GET","POST"])
def planner():
 if request.method=="POST":
  act=request.form.get("action")
  with db() as c:
   if act=="subject":
    c.execute("INSERT INTO subjects(name,marks,difficulty,exam_date,topics) VALUES(?,?,?,?,?)",(request.form["name"],int(request.form["marks"]),int(request.form["difficulty"]),request.form.get("exam_date",""),request.form.get("topics","")))
    flash("Subject added.","success")
   elif act=="slot":
    c.execute("INSERT INTO slots(day,start,end,subject,kind,room) VALUES(?,?,?,?,?,?)",(request.form["day"],request.form["start"],request.form["end"],request.form["subject"],request.form["kind"],request.form.get("room","")))
    flash("Timetable slot added.","success")
   elif act=="delete": c.execute("DELETE FROM slots WHERE id=?",(request.form["id"],))
  return redirect(url_for("planner"))
 with db() as c: subjects=c.execute("SELECT * FROM subjects ORDER BY name").fetchall(); slots=c.execute("SELECT * FROM slots ORDER BY CASE day WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END,start").fetchall()
 return render_template("planner.html",subjects=subjects,slots=slots)
@app.route("/attendance",methods=["GET","POST"])
def attendance():
 if request.method=="POST":
  with db() as c:c.execute("INSERT INTO attendance(name,role,class_name,day,status,marked) VALUES(?,?,?,?,?,?)",(request.form["name"],request.form["role"],request.form.get("class_name",""),request.form.get("day") or date.today().isoformat(),request.form["status"],datetime.now().strftime("%H:%M:%S")))
  flash("Attendance saved.","success"); return redirect(url_for("attendance"))
 role=request.args.get("role","All")
 with db() as c:
  rows=c.execute("SELECT * FROM attendance "+("WHERE role=? " if role in ("Student","Teacher") else "")+"ORDER BY id DESC LIMIT 100",(role,) if role in ("Student","Teacher") else ()).fetchall()
 return render_template("attendance.html",rows=rows,role=role,today=date.today().isoformat())
@app.route("/reports")
def reports():
 with db() as c:
  qs=c.execute("SELECT * FROM quiz_results ORDER BY id DESC LIMIT 10").fetchall()
  vs=c.execute("SELECT * FROM viva_results ORDER BY id DESC LIMIT 10").fetchall()
  ats=c.execute("SELECT role,COUNT(*) total,SUM(status='Present') present FROM attendance GROUP BY role").fetchall()
 return render_template("reports.html",qs=qs,vs=vs,ats=ats)
init()

if __name__=="__main__":
 app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
