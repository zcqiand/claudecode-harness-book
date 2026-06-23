from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expense.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# 初始化迁移目录（只需执行一次）
# flask db init

# 创建初始迁移（只需执行一次）
# flask db migrate -m "Initial migration"

# 应用迁移到数据库
# flask db upgrade