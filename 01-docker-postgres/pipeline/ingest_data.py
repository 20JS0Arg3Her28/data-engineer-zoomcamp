# import click
# import pandas as pd
# from sqlalchemy import create_engine
# from tqdm.auto import tqdm

# dtype = {
#     "VendorID": "Int64",
#     "passenger_count": "Int64",
#     "trip_distance": "float64",
#     "RatecodeID": "Int64",
#     "store_and_fwd_flag": "string",
#     "PULocationID": "Int64",
#     "DOLocationID": "Int64",
#     "payment_type": "Int64",
#     "fare_amount": "float64",
#     "extra": "float64",
#     "mta_tax": "float64",
#     "tip_amount": "float64",
#     "tolls_amount": "float64",
#     "improvement_surcharge": "float64",
#     "total_amount": "float64",
#     "congestion_surcharge": "float64"
# }

# parse_dates = [
#     "tpep_pickup_datetime",
#     "tpep_dropoff_datetime"
# ]

# @click.command()
# @click.option('--pg-user', default='root', help='PostgreSQL user')
# @click.option('--pg-pass', default='root', help='PostgreSQL password')
# @click.option('--pg-host', default='localhost', help='PostgreSQL host')
# @click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
# @click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
# @click.option('--year', default=2021, type=int, help='Year of the data')
# @click.option('--month', default=1, type=int, help='Month of the data')
# @click.option('--target-table', default='yellow_taxi_data', help='Target table name')
# @click.option('--chunksize', default=100000, type=int, help='Chunk size for reading CSV')
# def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunksize):
#     """Ingest NYC taxi data into PostgreSQL database."""
#     # Read the sample of the data
#     prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
#     url = f"{prefix}yellow_tripdata_{year}-{month:02d}.csv.gz"

#     # ## Create database connection
#     engine = create_engine(f'postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

#     # ## Ingesting Data in Chunks
#     df_iter = pd.read_csv(
#         url,
#         dtype=dtype,
#         parse_dates=parse_dates,
#         iterator=True,
#         chunksize=chunksize
#     )

#     # ## Complete ingestion loop
#     first = True

#     for df_chunk in tqdm(df_iter):
#         if first:
#             # Create table schema (no data)
#             df_chunk.head(0).to_sql(
#                 name=target_table,
#                 con=engine,
#                 if_exists="replace"
#             )
#             first = False
#             print("Table created")

#         # Insert chunk
#         df_chunk.to_sql(
#             name=target_table,
#             con=engine,
#             if_exists="append"
#         )

#         print(f"Inserted: {len(df_chunk)}")

# if __name__ == "__main__":
#     run()

# ## Alternative approach (without first flag)
# first_chunk = next(df_iter)

# first_chunk.head(0).to_sql(
#     name="yellow_taxi_data",
#     con=engine,
#     if_exists="replace"
# )

# print("Table created")

# first_chunk.to_sql(
#     name="yellow_taxi_data",
#     con=engine,
#     if_exists="append"
# )

# print(f"Inserted first chunk: {len(first_chunk)}")

# for df_chunk in tqdm(df_iter):
#     df_chunk.to_sql(
#         name="yellow_taxi_data",
#         con=engine,
#         if_exists="append"
#     )
#     print(f"Inserted chunks: {len(df_chunk)}")


import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm

# Tipos que pandas no adivina bien, de todos los archivos del curso.
# Las claves que un archivo no tenga se ignoran, así que un solo diccionario sirve para todos.
dtype = {
    # viajes (amarillos y verdes comparten casi todo)
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64",
    "ehail_fee": "float64",      # solo verdes
    "trip_type": "Int64",        # solo verdes
    # zonas
    "LocationID": "Int64",
    "Borough": "string",
    "Zone": "string",
    "service_zone": "string",
}


@click.command()
@click.option('--url', required=True, help='URL o ruta del CSV')
@click.option('--target-table', required=True, help='Tabla destino')
@click.option('--pg-user', default='root')
@click.option('--pg-pass', default='root')
@click.option('--pg-host', default='localhost')
@click.option('--pg-port', default=5432, type=int)
@click.option('--pg-db', default='ny_taxi')
@click.option('--chunksize', default=100000, type=int)
def run(url, target_table, pg_user, pg_pass, pg_host, pg_port, pg_db, chunksize):
    """Carga un CSV a Postgres por lotes."""
    engine = create_engine(f"postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}")

    df_iter = pd.read_csv(url, dtype=dtype, iterator=True, chunksize=chunksize)

    first = True
    for df_chunk in tqdm(df_iter):
        # toda columna que termine en _datetime es una fecha, venga del archivo que venga
        for col in df_chunk.columns:
            if col.endswith("_datetime"):
                df_chunk[col] = pd.to_datetime(df_chunk[col])

        if first:
            df_chunk.head(0).to_sql(name=target_table, con=engine, if_exists="replace", index=False)
            first = False
            print("Table created")

        df_chunk.to_sql(name=target_table, con=engine, if_exists="append", index=False)
        print(f"Inserted: {len(df_chunk)}")


if __name__ == "__main__":
    run()