# Author: Q
# Date:   2023-3-26
# Desc:   数据库命令行文件

import os
import click
import asyncio
from pprint import pprint
from tortoise import Tortoise, run_async
from tortoise.transactions import in_transaction
from tortoise.exceptions import IntegrityError
from app.orm import t_instance_serialize, t_queryset_serialize
from app.orm.models.auth import *
from app.orm.models.system import SystemSetting
from app.conf import get_config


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
    custom_config = get_config()
    try:
        async with in_transaction() as connector:
            # 全站管理
            all_site_manager_permission = await MenuPermission.create(name="全站管理",
                                                                      code=f"{custom_config.CUSTOM_APP_NAME}.admin.all_site_manager")
            # 用户管理
            user_manager_menu_permission = await MenuPermission.create(name="用户管理",
                                                                  code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_menu",
                                                                  parent=all_site_manager_permission)
            user_manager_permission = await MenuPermission.create(name="用户管理",
                                                                  code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_table",
                                                                  parent=user_manager_menu_permission)
            # 用户管理及其子权限
            await MenuPermission.create(name="用户数据",code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_data",
                                        parent=user_manager_permission)
            await MenuPermission.create(name="添加用户", code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_add",
                                        parent=user_manager_permission)
            await MenuPermission.create(name="删除用户", code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_del",
                                        parent=user_manager_permission)
            user_admin_modify_permission = await MenuPermission.create(name="修改用户",
                                                                       code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_admin_modify",
                                                                       parent=user_manager_permission)
            await MenuPermission.create(name="修改用户信息",
                                        code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_info_admin_modify",
                                        parent=user_admin_modify_permission)
            await MenuPermission.create(name="修改用户密码",
                                        code=f"{custom_config.CUSTOM_APP_NAME}.admin.user_psw_admin_modify",
                                        parent=user_admin_modify_permission)
            # 角色管理及其子权限
            role_manager_permission = await MenuPermission.create(name="角色管理",
                                                                  code=f"{custom_config.CUSTOM_APP_NAME}.admin.role_table",
                                                                  parent=user_manager_menu_permission)
            await MenuPermission.create(name="角色数据", code=f"{custom_config.CUSTOM_APP_NAME}.admin.role_data",
                                        parent=role_manager_permission)
            await MenuPermission.create(name="添加角色", code=f"{custom_config.CUSTOM_APP_NAME}.admin.role_add",
                                        parent=role_manager_permission)
            await MenuPermission.create(name="删除角色", code=f"{custom_config.CUSTOM_APP_NAME}.admin.role_del",
                                        parent=role_manager_permission)
            await MenuPermission.create(name="修改角色", code=f"{custom_config.CUSTOM_APP_NAME}.admin.role_modify",
                                        parent=role_manager_permission)
            # 系统设置及其子权限
            system_settings_menu_permission = await MenuPermission.create(name="系统配置",
                                                                     code=f"{custom_config.CUSTOM_APP_NAME}.admin.system_menu",
                                                                     parent=all_site_manager_permission)
            await MenuPermission.create(name="认证配置",
                                        code=f"{custom_config.CUSTOM_APP_NAME}.admin.system_auth_modify",
                                        parent=system_settings_menu_permission)
    except IntegrityError as e:
        click.echo("初始化权限失败，已有需初始化的权限存在")


@cli.command()
def init_app():
    """程序初始化"""

    async def inner():
        custom_config = get_config()
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        click.echo("正在创建固定不变的菜单权限")
        # 创建固定不变的菜单权限
        permission_inited = await init_menu_permission()
        # 使用事务
        async with in_transaction() as connect:
            click.echo("正在创建初始管理员角色")
            await Role.get_or_none()
            init_super_admin_role = await Role.get_or_create(name="初始超级管理员",
                                                             defaults={
                                                                "description": "init-app初始化时创建的超级管理员"
                                                             })
            if init_super_admin_role[1]:
                click.echo("正在添加初始管理员角色权限")
                menu_permissions = await MenuPermission.all()
                await init_super_admin_role[0].menu_permissions.add(*menu_permissions)
            else:
                click.echo("初始管理员角色已存在")
            # 创建初始管理员
            user = await User.get_or_none(username=custom_config.CUSTOM_DEFAULT_ADMIN_USERNAME)
            if user is None:
                click.echo("正在创建初始管理员")
                user = User(username=custom_config.CUSTOM_DEFAULT_ADMIN_USERNAME, description="初始超级管理员")
                await user.set_psw(custom_config.CUSTOM_DEFAULT_ADMIN_PSW)
                await user.save()
                await user.refresh_from_db()
                await init_super_admin_role[0].users.add(user)
            else:
                reset_psw_confirm = click.confirm("初始管理员已存在,是否需要重置其密码?")
                if reset_psw_confirm:
                    await user.set_psw(custom_config.CUSTOM_DEFAULT_ADMIN_PSW)
                    await user.save()

    asyncio.run(inner())


@cli.command()
def testdb():
    """ORM测试"""

    async def inner():
        from tortoise.contrib.pydantic.creator import pydantic_model_creator, pydantic_queryset_creator
        from typing import List
        custom_config = get_config()
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        res = await t_queryset_serialize(MenuPermission, MenuPermission.filter(parent=None),
                                         include=("id", "name", "childrens"), allow_cycles=True, max_recursion=10)
        pprint(res)

    run_async(inner())


if __name__ == "__main__":
    cli()
