import marimo

__generated_with = "0.15.2"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import io

    import marimo as mo
    import altair as alt
    import duckdb
    import pandas as pd
    import requests
    import micropip
    return alt, io, micropip, mo, pd, requests


@app.cell(hide_code=True)
async def _(micropip):
    await micropip.install(
        "https://duckdb.github.io/duckdb-pyodide/wheels/duckdb-1.2.0-cp312-cp312-pyodide_2024_0_wasm32.whl"
    )
    return


@app.cell(hide_code=True)
def _(mo):
    subscription_key = mo.ui.text(kind="password", placeholder="OCP Subscription Key...")
    subscription_key
    return (subscription_key,)


@app.cell(hide_code=True)
def _(io, pd, requests, subscription_key):
    url = "https://api.data.stats.govt.nz/rest/data/STATSNZ,INC_INC_002,1.0/all?dimensionAtObservation=AllDimensions&format=csvfile"
    response = requests.get(url, headers={"Ocp-Apim-Subscription-Key": subscription_key.value})
    buffer = io.BytesIO(response.content)
    income = pd.read_csv(buffer)
    return (income,)


@app.cell(hide_code=True)
def _(income, mo):
    people_count = mo.sql(
        f"""
        SELECT 
            "IND2_INC_INC_002: Industry"[4:] as industry,
            SUM(cast("OBS_VALUE" as int)) as number_of_people
        FROM income
        WHERE "MEASURE_INC_INC_002: Measure" = 'NO_PEOPLE'
            AND "IND2_INC_INC_002: Industry" != '98: Total All Industry Groups'
        GROUP BY ALL
        ORDER BY number_of_people
        """,
        output=False
    )
    return (people_count,)


@app.cell(hide_code=True)
def _(alt, people_count):
    _chart = (
        alt.Chart(people_count)
        .mark_bar()
        .encode(
            x=alt.X("number_of_people", title="Number of People"),
            y=alt.Y("industry", title="Industry").sort("-x"),
            tooltip=["number_of_people", "industry"],
        )
    )
    _chart
    return


if __name__ == "__main__":
    app.run()
