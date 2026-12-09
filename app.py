import os, sqlite3, secrets, hashlib
from flask import Flask, request, jsonify, send_from_directory, session
app=Flask(__name__, static_folder='static'); app.secret_key=os.getenv('SECRET_KEY',secrets.token_hex(32)); password=os.getenv('ADMIN_PASSWORD','tree2026'); app.config['MAX_CONTENT_LENGTH']=10*1024*1024
def db():
 c=sqlite3.connect('tree.db'); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.executescript('CREATE TABLE IF NOT EXISTS teachers(id INTEGER PRIMARY KEY, name TEXT, subject TEXT, votes INTEGER DEFAULT 0, images TEXT, position INTEGER DEFAULT 0); CREATE TABLE IF NOT EXISTS votes(teacher_id INTEGER, voter TEXT, UNIQUE(teacher_id,voter));')
 if not c.execute('SELECT count(*) FROM teachers').fetchone()[0]: c.executemany('INSERT INTO teachers(name,subject,images,position) VALUES(?,?,?,?)',[(n,s,'/uploads/example.png',i) for i,(n,s) in enumerate([('Анна Сергеевна','Математика'),('Ирина Викторовна','Литература'),('Александр Николаевич','История'),('Мария Андреевна','Биология'),('Дмитрий Павлович','Физика'),('Елена Олеговна','Английский язык')])])
@app.get('/')
def index(): return send_from_directory('static','index.html')
@app.get('/uploads/<path:name>')
def files(name): return send_from_directory('uploads',name)
@app.get('/api/teachers')
def teachers():
 with db() as c: return jsonify([dict(x) for x in c.execute('SELECT * FROM teachers ORDER BY position,id')])
@app.post('/api/vote/<int:tid>')
def vote(tid):
 token=(request.json or {}).get('voter','')
 if not isinstance(token,str) or not 16<=len(token)<=128: return jsonify(error='Некорректный идентификатор'),400
 with db() as c:
  if not c.execute('SELECT id FROM teachers WHERE id=?',(tid,)).fetchone(): return jsonify(error='Не найдено'),404
  try: c.execute('INSERT INTO votes VALUES(?,?)',(tid,hashlib.sha256(token.encode()).hexdigest())); c.execute('UPDATE teachers SET votes=votes+1 WHERE id=?',(tid,))
  except sqlite3.IntegrityError: return jsonify(error='Вы уже голосовали за этого преподавателя'),409
  return jsonify(ok=True)
@app.post('/api/login')
def login():
 if secrets.compare_digest(str((request.json or {}).get('password','')),password): session['admin']=True; return jsonify(ok=True)
 return jsonify(error='Неверный пароль'),401
@app.post('/api/logout')
def logout(): session.clear(); return jsonify(ok=True)
@app.post('/api/admin/teachers')
def add():
 if not session.get('admin'): return jsonify(error='Нет доступа'),401
 d=request.json or {}; name=str(d.get('name','')).strip()
 if not name: return jsonify(error='Укажите имя'),400
 with db() as c: c.execute('INSERT INTO teachers(name,subject,images,position) VALUES(?,?,?,?)',(name,'','/uploads/example.png',int(d.get('position',0))))
 return jsonify(ok=True)
@app.route('/api/admin/teachers/<int:tid>',methods=['PUT','DELETE'])
def edit(tid):
 if not session.get('admin'): return jsonify(error='Нет доступа'),401
 with db() as c:
  if request.method=='DELETE': c.execute('DELETE FROM votes WHERE teacher_id=?',(tid,)); c.execute('DELETE FROM teachers WHERE id=?',(tid,)); return jsonify(ok=True)
  d=request.json or {}; name=str(d.get('name','')).strip()
  if not name: return jsonify(error='Укажите имя'),400
  try: votes=max(0,int(d.get('votes',0))); pos=int(d.get('position',0))
  except: return jsonify(error='Неверные числа'),400
  c.execute('UPDATE teachers SET name=?,subject=?,images=?,position=?,votes=? WHERE id=?',(name,str(d.get('subject','')),str(d.get('images','')),pos,votes,tid)); return jsonify(ok=True)
@app.post('/api/admin/upload')
def upload():
 if not session.get('admin'): return jsonify(error='Нет доступа'),401
 f=request.files.get('file'); ext=os.path.splitext(f.filename)[1].lower() if f else ''
 if ext not in ('.png','.jpg','.jpeg','.webp'): return jsonify(error='Нужен PNG, JPG или WebP'),400
 name=secrets.token_hex(12)+ext; f.save('uploads/'+name); return jsonify(url='/uploads/'+name)
if __name__=='__main__': app.run(host='0.0.0.0',port=8000)
