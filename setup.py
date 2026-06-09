from setuptools import setup, find_packages

setup(
    name="my_databricks_connector",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "databricks-sdk",
        "databricks-sql-connector"
    ]
)
