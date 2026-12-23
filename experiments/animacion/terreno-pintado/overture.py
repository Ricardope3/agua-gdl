"""Baja un tema de Overture Maps (edición 2026-12-16.0) recortado al área metropolitana.  python3 overture.py CARPETA TEMA TIPO "columnas" SALIDA.parquet   (necesita duckdb)
Con solo CARPETA instala las extensiones de duckdb ahí y termina: va antes de correr varios a la vez, que si no se estorban al instalarlas."""
import os, sys, time
import duckdb
carpeta = sys.argv[1]; t = time.time(); c = duckdb.connect(); c.execute(f"set home_directory='{carpeta}'")
c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set memory_limit='2GB';set threads=4;set preserve_insertion_order=false")
if len(sys.argv) < 6: sys.exit()
tema, tipo, cols, sal = sys.argv[2:6]
c.execute(f"""copy (select {cols}, st_aswkb(geometry) g from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme={tema}/type={tipo}/*', hive_partitioning=0)
 where bbox.xmin < -103.13 and bbox.xmax > -103.62 and bbox.ymin < 20.83 and bbox.ymax > 20.38) to '{carpeta}/{sal}.tmp' (format parquet)""")
os.replace(f'{carpeta}/{sal}.tmp', f'{carpeta}/{sal}'); print(tipo, c.execute(f"select count(*) from '{carpeta}/{sal}'").fetchone()[0], 'elementos,', round(time.time() - t), 's', flush=True)
