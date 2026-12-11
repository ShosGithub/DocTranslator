from flask_restful import Api as FlaskRestfulApi
from flask_jwt_extended import JWTManager
from flask_jwt_extended.exceptions import JWTExtendedException, NoAuthorizationError
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from flask_migrate import Migrate

from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from pathlib import Path
from app.utils.jwt_utils import (
    configure_jwt_callbacks,
    MSG_EXPIRED_TOKEN,
    MSG_INVALID_TOKEN,
    MSG_MISSING_TOKEN,
)

# 初始化扩展实例

mail = Mail()
limiter = Limiter(key_func=get_remote_address)


class Api(FlaskRestfulApi):
    """Flask-RESTful Api that maps JWT authentication errors to 401.

    Flask-RESTful 会替换 app.handle_exception，app 级 errorhandler 对其资源
    路由不生效，未识别的异常会被转成 500。这里按异常继承关系统一处理鉴权错误，
    避免 token 缺失/无效/过期伪装成服务器内部错误。
    """

    def handle_error(self, e):
        if isinstance(e, (JWTExtendedException, InvalidTokenError)):
            if isinstance(e, NoAuthorizationError):
                message = MSG_MISSING_TOKEN
            elif isinstance(e, ExpiredSignatureError):
                message = MSG_EXPIRED_TOKEN
            else:
                message = MSG_INVALID_TOKEN
            return self.make_response({'code': 401, 'message': message}, 401)
        return super().handle_error(e)


# 创建扩展实例（尚未初始化）
api = Api()

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
def init_extensions(app):
    """初始化所有扩展"""
    db.init_app(app)
    jwt.init_app(app)
    # 拦截jwt
    configure_jwt_callbacks(jwt)
    mail.init_app(app)
    migrate.init_app(
        app,
        db,
        directory=str(Path(app.root_path).parent / 'migrations'),
    )

