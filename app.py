from flask import Flask, render_template, redirect, url_for, flash, session
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length
import bcrypt

# 初始化 Flask 应用
app = Flask(__name__)
# 配置密钥（生产环境中请改为随机的复杂字符串，且不要硬编码）
app.secret_key = 'your-secret-key-keep-it-safe-123456'

# 模拟用户数据库（实际项目中使用数据库存储）
# 存储格式：{用户名: 加密后的密码}
users = {
    "admin": bcrypt.hashpw(b"123456", bcrypt.gensalt()),  # 密码: 123456
    "user1": bcrypt.hashpw(b"password123", bcrypt.gensalt())  # 密码: password123
}

# 登录表单类
class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[
        DataRequired(message='用户名不能为空'),
        Length(min=3, max=20, message='用户名长度需在3-20个字符之间')
    ])
    password = PasswordField('密码', validators=[
        DataRequired(message='密码不能为空'),
        Length(min=6, message='密码长度不能少于6个字符')
    ])
    submit = SubmitField('登录')

# 检查用户是否已登录的装饰器
def login_required(f):
    def wrapper(*args, **kwargs):
        if 'username' not in session:
            flash('请先登录！', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# 首页路由
@app.route('/')
def index():
    if 'username' in session:
        return f'欢迎回来，{session["username"]}！<br><a href="/logout">退出登录</a>'
    return '你尚未登录<br><a href="/login">前往登录</a>'

# 登录路由
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data.encode('utf-8')  # 转换为字节
        
        # 检查用户是否存在
        if username not in users:
            flash('用户名不存在！', 'danger')
            return redirect(url_for('login'))
        
        # 验证密码
        if bcrypt.checkpw(password, users[username]):
            # 登录成功，记录会话
            session['username'] = username
            flash('登录成功！', 'success')
            return redirect(url_for('index'))
        else:
            flash('密码错误！', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html', form=form)

# 登出路由
@app.route('/logout')
def logout():
    # 清除会话中的用户名
    session.pop('username', None)
    flash('已成功退出登录！', 'info')
    return redirect(url_for('index'))

# 受保护的页面（需要登录才能访问）
@app.route('/protected')
@login_required
def protected():
    return f'这是受保护的页面，只有登录用户才能访问！<br>当前用户：{session["username"]}<br><a href="/">返回首页</a>'

if __name__ == '__main__':
    # 开启调试模式（生产环境请关闭）

    import os

if __name__ == '__main__':
    # 从环境变量获取端口，Railway 会自动提供这个值
    port = int(os.environ.get('PORT', 5000))
    # 绑定到 0.0.0.0，让外部可以访问，同时关闭调试模式
    app.run(host='0.0.0.0', port=port, debug=False)
