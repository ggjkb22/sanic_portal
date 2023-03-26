# Author: Q
# Date:   2023-3-19
# Desc:   将 ORM 的 session 注入请求上下文

from contextvars import ContextVar
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from sanic.request import Request
from sanic.response import HTTPResponse
from app.orm import bind

__all__ = [
    "orm_sessionmaker", "coroutine_session_ctx", "inject_orm_session", "close_orm_session"
]

# 定义一个用于创建session实例的对象
orm_sessionmaker = sessionmaker(bind, class_=AsyncSession, expire_on_commit=False)

# 这个全局变量主要用于在作用域中没有"请求对象(request)"的情况下使用当前协程中的ORM的session实例
# ContextVar 在异步函数中是可以直接使用的,不需要 with Context
coroutine_session_ctx = ContextVar("session")


async def inject_orm_session(request: Request):
    """ ORM session 请求中间件
    1. 在每次请求前将ORM的 session 注入请求上下文
    2. 同时将 session 实例的上下文变量的Token也存入请求上下文中,用于在响应中间件中reset该上下文变量,
    也用于在无request对象的情况下调用当前请求的ORM session
    """
    # 创建 ORM 的 session实例,将其存储在请求上下文中
    request.ctx.orm_session = orm_sessionmaker()
    # 将 session 实例的上下文变量的Token也存入请求上下文中,用于在响应中间件中reset该上下文变量
    request.ctx.orm_session_ctx_token = coroutine_session_ctx.set(request.ctx.orm_session)


async def close_orm_session(request: Request, response: HTTPResponse):
    """ ORM session 响应中间件
    1. 将全局上下文变量中的ORM session重置
    2. 在每次响应后关闭ORM 的session实例
    """
    # 如果连接session没有创建则为了避免不必要的异常而直接返回
    # 报错原因主要和中间件执行顺序有关,例如csrf保护的中间件弹出CSRF异常时
    # inject_orm_session 请求中间件直接就不会执行,因此也就无需重置上下文和关闭session
    if not hasattr(request.ctx, "orm_session_ctx_token"):
        return
    # 将全局上下文变量中的ORM session重置
    coroutine_session_ctx.reset(request.ctx.orm_session_ctx_token)
    # 关闭ORM session进而释放资源
    await request.ctx.orm_session.close()
