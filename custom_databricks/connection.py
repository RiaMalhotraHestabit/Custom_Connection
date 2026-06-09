from typing import Iterable
from databricks import sql
from metadata.ingestion.api.common import Entity  # type: ignore
from metadata.ingestion.api.source import Source  # type: ignore
from metadata.generated.schema.api.data.createDatabase import CreateDatabaseRequest  # type: ignore
from metadata.generated.schema.api.data.createTable import CreateTableRequest  # type: ignore
from metadata.generated.schema.entity.data.table import Column, DataType  # type: ignore

class CustomDatabricksConnector(Source):
    def __init__(self, config, metadata_config):
        super().__init__()
        self.config = config
        self.metadata_config = metadata_config

        # Read parameters passed securely from the OpenMetadata UI Key-Value grid
        connection_options = self.config.connectionOptions.__root__ or {}
        self.server_hostname = connection_options.get("host")
        self.http_path = connection_options.get("http_path")
        self.access_token = connection_options.get("token")

    def prepare(self):
        pass

    def next_record(self) -> Iterable[Entity]:
        try:
            # 1. Yield a logical Database/Catalog container to OpenMetadata
            yield CreateDatabaseRequest(
                name="custom_databricks_catalog",
                displayName="Custom Databricks Catalog"
            )

            # 2. Establish live outbound connection to Databricks SQL Endpoint
            with sql.connect(
                server_hostname=self.server_hostname,
                http_path=self.http_path,
                access_token=self.access_token
            ) as conn:
                with conn.cursor() as cursor:
                    # Query Databricks to list tables
                    cursor.execute("SHOW TABLES IN default")
                    tables = cursor.fetchall()

                    for table_row in tables:
                        table_name = table_row[1]  # Extracting table name column

                        # 3. Yield each discovered table to the catalog map
                        yield CreateTableRequest(
                            name=table_name,
                            columns=[
                                Column(name="id", dataType=DataType.INT),
                                Column(name="raw_data", dataType=DataType.STRING)
                            ],
                            database="custom_databricks_catalog"
                        )
        except Exception as err:
            self.status.failure(f"Databricks custom ingestion failed: {err}")

    def get_status(self):
        return self.status

    def close(self):
        pass
