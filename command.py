# Author: Q
# Date:   2023-3-26
# Desc:   数据库命令行文件

import click
from tortoise import Tortoise, run_async
from tortoise.transactions import atomic
from app.conf import get_config
from app.orm.models.auth import User
from app.orm.models.article import Article, Category, Tag

# 获取应用全局配置
custom_config = get_config()


@click.group()
def cli():
    """命令行组"""
    pass


@cli.command()
def initdb():
    """初始化数据库"""

    async def inner_init():
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        await Tortoise.generate_schemas()

    run_async(inner_init())
    click.echo("数据库创建成功!")


@cli.command()
def dropdb():
    """删除整个数据库"""
    drop_confirm = click.confirm("该操作会删除整个数据库,是否继续?")
    if not drop_confirm:
        return

    async def inner():
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        await Tortoise._drop_databases()
        click.echo("数据库删除成功")

    run_async(inner())


@cli.command()
def testdb():
    """测试"""

    async def inner():
        await Tortoise.init(config=custom_config.CUSTOM_TORTOISE_ORM_CFG)
        # category_1 = await Category.create(name="测试1")
        user_1 = await User.create(username="你好世界")
        article_1 = await Article.create(title="测试文章11111", author=user_1)
        tag_1 = await Tag.create(name="测试标签")
        article_1.tags.add(tag_1, through_default={"test_field": "测试中间表字段"})

    run_async(inner())


if __name__ == "__main__":
    cli()
