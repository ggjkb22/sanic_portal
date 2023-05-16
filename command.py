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


async def init_menu_permission():
    """创建固定不变的菜单权限"""
    # 全站管理
    all_site_manager_permission = await MenuPermission.get_or_create(name="全站管理")
    if not all_site_manager_permission[1]:
        return True
    all_site_manager_permission = all_site_manager_permission[0]
    # 用户管理
    user_manager_permission = await MenuPermission.create(name="用户管理", parent=all_site_manager_permission)
    # 用户管理及其子权限
    user2_manager_permission = await MenuPermission.create(name="用户管理", parent=user_manager_permission)
    await MenuPermission.create(name="添加用户", parent=user2_manager_permission)
    await MenuPermission.create(name="删除用户", parent=user2_manager_permission)
    await MenuPermission.create(name="修改用户", parent=user2_manager_permission)
    # 角色管理及其子权限
    role_manager_permission = await MenuPermission.create(name="角色管理", parent=user_manager_permission)
    await MenuPermission.create(name="添加角色", parent=role_manager_permission)
    await MenuPermission.create(name="删除角色", parent=role_manager_permission)
    await MenuPermission.create(name="修改角色", parent=role_manager_permission)
    # 系统设置及其子权限
    system_settings_permission = await MenuPermission.create(name="系统配置", parent=all_site_manager_permission)
    await MenuPermission.create(name="认证配置", parent=system_settings_permission)


@cli.command()
def init_app():
    """程序初始化"""

    async def inner():
        custom_config = get_config()
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        click.echo("正在创建固定不变的菜单权限")
        # 创建固定不变的菜单权限
        permission_inited = await init_menu_permission()
        if permission_inited:
            click.echo("菜单权限无需初始化")
        click.echo("正在创建初始管理员角色")
        menu_permissions = await MenuPermission.all()
        Role.create()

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


if __name__ == "__main__":
    cli()
