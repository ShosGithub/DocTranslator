from .response import APIResponse

# 统一的 JWT 鉴权错误消息（app.extensions.Api 与 JWTManager callbacks 共用）
MSG_MISSING_TOKEN = '未提供身份验证信息，请重新登录'
MSG_EXPIRED_TOKEN = '身份验证信息已过期，请重新登录'
MSG_INVALID_TOKEN = '身份验证失败，请重新登录'


def configure_jwt_callbacks(jwt):
    """
    配置 JWT 的错误处理回调函数。
    注意：Flask-RESTful 资源路由的鉴权错误实际由 app.extensions.Api 子类处理，
    这些 loader 仅作为非 FR 路由或测试模式下的回退路径，消息保持同一语言与结构。
    :param jwt: 已初始化的 JWTManager 实例
    """
    # 拦截 Token 过期错误
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return APIResponse.unauthorized(message=MSG_EXPIRED_TOKEN)

    # 拦截无效 Token 错误
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return APIResponse.unauthorized(message=MSG_INVALID_TOKEN)

    # 拦截缺少 Token 的情况
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return APIResponse.unauthorized(message=MSG_MISSING_TOKEN)

    @jwt.token_verification_loader
    def verify_token_role(jwt_header, jwt_payload):
        return jwt_payload.get('role') in {'user', 'admin'}

    @jwt.token_verification_failed_loader
    def invalid_role_callback(jwt_header, jwt_payload):
        return APIResponse.unauthorized(message="Token role is missing or invalid")


