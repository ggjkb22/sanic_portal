# Author: Q
# Date:   2023-3-26
# Desc:   数据库命令行文件

import os
import click
import asyncio
from pprint import pprint
from tortoise import Tortoise, run_async
from tortoise.transactions import in_transaction
from tortoise.contrib.pydantic import pydantic_model_creator, pydantic_queryset_creator
from pydantic import ValidationError
from app.conf import get_config
from app.orm import t_instance_serialize, t_queryset_serialize
from app.orm.models.auth import *
from app.orm.models.system import SystemSetting


# 开启SQL输出
# import logging
# logging.basicConfig()
# logging.getLogger('tortoise').setLevel(logging.DEBUG)


@click.group()
def cli():
    """命令行组"""
    pass


@cli.command()
def init_db():
    """初始化数据库"""
    os.system("aerich init -t aerich_orm.TORTOISE_ORM_CONF")
    os.system("aerich init-db")


@cli.command()
@click.option("--name", prompt="迁移说明", help="迁移说明")
def migrate_db(name: str):
    """迁移数据库"""
    os.system(f"aerich migrate --name '{name}'")
    os.system("aerich upgrade")


@cli.command()
def dropdb():
    """清空整个数据库"""
    drop_confirm = click.confirm("该操作会删除整个数据库,是否继续?")
    if not drop_confirm:
        return
    click.echo("Tortoise没有内置清空数据库内表的方法,请手动删除")


@cli.command()
def init_app():
    """程序初始化"""
    async def inner():
        custom_config = get_config()
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        # 使用事务
        async with in_transaction() as connect:
            # 创建初始管理员
            user = await User.get_or_none(username=custom_config.CUSTOM_DEFAULT_ADMIN_USERNAME)
            if user is None:
                click.echo("正在创建初始管理员")
                user = User(username=custom_config.CUSTOM_DEFAULT_ADMIN_USERNAME, description="初始管理员")
                await user.set_psw(custom_config.CUSTOM_DEFAULT_ADMIN_PSW)
                await user.save()
            else:
                reset_psw_confirm = click.confirm("初始管理员已存在,是否需要重置其密码?")
                if reset_psw_confirm:
                    await user.set_psw(custom_config.CUSTOM_DEFAULT_ADMIN_PSW)
                    await user.save()
            # 初始化系统设置(这个要用到cache_redis)
            # await SystemSetting.auto_get_settings()

    asyncio.run(inner())

@cli.command()
def testdb():
    """ORM测试"""
    min_psw_length = 0
    max_psw_length = 0
    async def inner():
        nonlocal min_psw_length, max_psw_length
        custom_config = get_config()
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        system_setting = await SystemSetting.get_or_init_settings_sql()
        min_psw_length = system_setting["min_psw_length"]
        max_psw_length = system_setting["max_psw_length"]
        print(min_psw_length, max_psw_length)
    run_async(inner())
    print(min_psw_length, max_psw_length)


    # async def inner():
    #     custom_config = get_config()
    #     # category = await Category.get_or_none(pk=1).prefetch_related("child_categories").select_related(
    #     #     "parent_category")
    #     # c = TOrmSerialize(Category, include=("id", "child_categories"))
    #     # a = await c.from_torm_instance(category)
    #     # print(a)
    #     # category_query_set = Category.filter(pk__lte=2).prefetch_related("child_categories").select_related(
    #     #     "parent_category")
    #     # b = await c.from_torm_queryset(category_query_set)
    #     # print(b["__root__"])
    #     await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
    #     user = User(username="qrj", description="测试管理员")
    #     await user.set_psw("hello_qrj")
    #     await user.save()
    #     # user = await User.get_or_none(pk=1)
    #     # res = await t_instance_serialize(User, user, exclude=("hashed_psw",))
    #     # res = await t_queryset_serialize(User, User.all(), exclude=("hashed_psw", ))
    #     # print(res)
    # run_async(inner())


if __name__ == "__main__":
    cli()
