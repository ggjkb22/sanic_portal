# Author: Q
# Date:   2023-3-26
# Desc:   数据库命令行文件

import click
from sqlalchemy import create_engine, text, insert, select, delete, update, join, bindparam
from sqlalchemy.orm import sessionmaker
from app.conf import get_config
from app.orm.models import *

# 获取应用全局配置
custom_config = get_config()

# 创建连接引擎
sync_bind = create_engine(custom_config.CUSTOM_ORM_SYNC_BIND, echo=True, future=True)


@click.group()
def cli():
    """命令行组"""
    pass


@cli.command()
def initdb():
    """初始化数据库
    必须要将需要创建的数据模型都导入才能创建对应的数据表
    """
    Base.metadata.create_all(sync_bind)
    click.echo("数据库创建成功!")


@cli.command()
@click.option("--init", is_flag=True, help="在删除数据表后进行初始化数据库操作")
def dropdb(init: bool):
    """清空数据库"""
    drop_confirm = click.confirm("该操作会删除数据库中的所有表,是否继续?")
    if not drop_confirm:
        return
    Base.metadata.drop_all(sync_bind)
    click.echo("数据库清空成功")
    if init:
        Base.metadata.create_all(sync_bind)
        click.echo("数据库创建成功!")


@cli.command()
def dbtest():
    orm_session = sessionmaker(sync_bind, expire_on_commit=False)
    session = orm_session()
    with session.begin():
        # insert_sql = insert(User).values(name="测试1", full_name="测试1全名")
        # session.execute(insert_sql)
        # select_sql = select(User)
        # result = conn.execute(select_sql)
        # print(result.fetchall())
        # delete_sql = delete(User).where(User.id == bindparam("user_id"))
        # data = [
        #     {"user_id":10},
        #     {"user_id":11},
        #     {"user_id":12},
        # ]
        # delete_result = conn.execute(delete_sql, data)
        # print(delete_result.rowcount)
        # select_sub_sql = select(User.id).where(User.id != 9).order_by(User.id).limit(1).scalar_subquery()
        # update_sub_select_sql = insert(Address).values(user_id=select_sub_sql, email_address="923207736@qq.com")
        # result = session.execute(update_sub_select_sql)
        # print(result.rowcount)
        # delete_sql = delete(User).where(User.id == 1)
        # delete_result = conn.execute(delete_sql)
        # print(delete_result.rowcount)
        # result = session.execute(select(User).where(User.id == 1))
        # click.echo(result.first()[0])
        # session.delete(result.first()[0])
        res = session.query(User).first()
        print(res.addresses)


@cli.command()
def async_dbtest():
    import asyncio
    from app.middles.orm_session_middle import orm_sessionmaker
    from sqlalchemy import Result
    async def aaa():
        session = orm_sessionmaker()
        async with session.begin():
            # sql = select(User).where(User.id == 1)
            # result = await session.execute(sql)
            # res: Result = result.fetchone()[0]
            # await res.addresses.append(Address(email_address="ada@qweq.com"))
            res = await session.query(User).first()
            print(res)

    asyncio.run(aaa())


if __name__ == "__main__":
    cli()
