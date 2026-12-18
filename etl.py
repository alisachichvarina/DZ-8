import sys
import numpy as np
import pandas as pd
from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, insert, text
engine = create_engine("postgresql+psycopg://postgres:postgres@localhost:5432/demo")
try:
    n = 10_000
    df = pd.DataFrame({
        "flight_id": np.arange(1, n + 1),
        "airport_code": np.random.choice(["DME", "SVO", "LED"], n),
        "distance": np.random.randint(100, 5001, n),
    })
    print(f"[1] Сгенерировано записей: {len(df)}")
    metadata = MetaData()
    flights_synth = Table("flights_synth", metadata,
        Column("flight_id", Integer, primary_key=True),
        Column("airport_code", String(3)),
        Column("distance", Integer))
    metadata.drop_all(engine)
    metadata.create_all(engine)
    with engine.connect() as conn:
        conn.execute(insert(flights_synth), df.to_dict("records"))
        data = pd.read_sql(text("SELECT * FROM flights_synth"), conn)
    print(f"[2] Таблица создана, выгружено строк: {len(data)}")
    data["flight_type"] = np.select(
        [data["distance"] < 1000, data["distance"] <= 3000],
        ["short", "medium"],
        default="long")
    filtered = data[(data["flight_type"] == "long") & (data["airport_code"] == "DME")]
    print(f"[3] После фильтрации (long, DME): {len(filtered)}")
    result = filtered.groupby("airport_code").agg(
        avg_distance=("distance", "mean"),
        flights_count=("flight_id", "count")).reset_index()
    print(result)
    result.to_csv("result.csv", index=False)
    print("[4] Результат сохранён в result.csv")
except Exception as e:
    print(f"Ошибка: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    engine.dispose()
