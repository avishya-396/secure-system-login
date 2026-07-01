
from flask import Flask,request,redirect,session,render_template_string
import sqlite3,bcrypt,re
app=Flask(__name__); app.secret_key="change_this_secret"
def db():
 c=sqlite3.connect("users.db")
 c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,email TEXT UNIQUE,password BLOB)")
 return c
REGISTER="""<h2>Register</h2><form method=post><input name=username required><br><input name=email type=email required><br><input name=password type=password required><br><button>Register</button></form><a href='/login'>Login</a>{{m}}"""
LOGIN="""<h2>Login</h2><form method=post><input name=email type=email required><br><input name=password type=password required><br><button>Login</button></form><a href='/register'>Register</a>{{m}}"""
DASH="<h2>Welcome {{u}}</h2><a href='/logout'>Logout</a>"
@app.route('/')
def h(): return redirect('/login')
@app.route('/register',methods=['GET','POST'])
def r():
 m=''
 if request.method=='POST':
  u=request.form['username'].strip();e=request.form['email'].strip();p=request.form['password']
  if not re.match(r'^[A-Za-z0-9_]{3,20}$',u): m='Bad username'
  elif len(p)<8: m='Password too short'
  else:
   try:
    con=db();con.execute('INSERT INTO users(username,email,password) VALUES(?,?,?)',(u,e,bcrypt.hashpw(p.encode(),bcrypt.gensalt())));con.commit();con.close();return redirect('/login')
   except Exception as ex:m=str(ex)
 return render_template_string(REGISTER,m=m)
@app.route('/login',methods=['GET','POST'])
def l():
 m=''
 if request.method=='POST':
  con=db();row=con.execute('SELECT username,password FROM users WHERE email=?',(request.form['email'],)).fetchone();con.close()
  if row and bcrypt.checkpw(request.form['password'].encode(),row[1]): session['user']=row[0];return redirect('/dashboard')
  m='Invalid credentials'
 return render_template_string(LOGIN,m=m)
@app.route('/dashboard')
def d():
 return redirect('/login') if 'user' not in session else render_template_string(DASH,u=session['user'])
@app.route('/logout')
def o(): session.clear();return redirect('/login')
if __name__=='__main__': db().close();app.run(debug=True)
