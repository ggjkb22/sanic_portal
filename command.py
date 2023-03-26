# Author: Q
# Date:   2023-3-26
# Desc:   数据库命令行文件

import click
from sqlalchemy import create_engine, text, insert, select, delete, update, bindparam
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
    with sync_bind.begin() as conn:
        # insert_sql = insert(User).values(name="测试1", full_name="测试1全名")
        # conn.execute(insert_sql)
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
        select_sub_sql = select(User.full_name).where(User.id != 9).order_by(User.id).limit(1).scalar_subquery()
        update_sub_select_sql = insert(Address).values(user_id=9,email_address=select_sub_sql)
        result = conn.execute(update_sub_select_sql)
        print(result.rowcount)


if __name__ == "__main__":
    cli()