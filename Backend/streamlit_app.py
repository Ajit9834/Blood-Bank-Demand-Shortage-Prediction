import os
from datetime import date

import pandas as pd
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from streamlit_client import BackendAPI, BackendAPIError, DEFAULT_API_BASE_URL


BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
SEASONS = ["Winter", "Spring", "Summer", "Monsoon"]

st.set_page_config(page_title="Blood Connect AI", page_icon="🩸", layout="wide")


def create_api_client() -> BackendAPI:
    base_url = os.getenv("BACKEND_API_URL", "").strip()
    if not base_url:
        try:
            base_url = st.secrets["BACKEND_API_URL"]
        except (KeyError, StreamlitSecretNotFoundError):
            base_url = DEFAULT_API_BASE_URL
    return BackendAPI(base_url)


def show_api_error(error: BackendAPIError) -> None:
    st.error(str(error))
    st.info("Check that BACKEND_API_URL points to the FastAPI service, including its /api path.")


def add_csv_download(api: BackendAPI, path: str, filename: str) -> None:
    try:
        content = api.get_csv(path)
    except BackendAPIError as error:
        show_api_error(error)
        return
    st.download_button(
        f"Download {filename}",
        data=content,
        file_name=filename,
        mime="text/csv",
    )


def render_overview(api: BackendAPI) -> None:
    st.subheader("Operations overview")
    try:
        inventory = api.get_json("/inventory").get("items", [])
        alerts = api.get_json("/alerts").get("alerts", [])
    except BackendAPIError as error:
        show_api_error(error)
        return

    total_stock = sum(item["current_blood_stock"] for item in inventory)
    high_risk = sum(item["shortage_risk"] == "High" for item in inventory)
    total_demand = sum(item["projected_demand"] for item in inventory)
    columns = st.columns(4)
    columns[0].metric("Blood groups", len(inventory))
    columns[1].metric("Current stock", f"{total_stock:,} units")
    columns[2].metric("Projected demand", f"{total_demand:,.0f} units")
    columns[3].metric("High-risk groups", high_risk)
    st.subheader("Inventory snapshot")
    st.dataframe(pd.DataFrame(inventory), width="stretch", hide_index=True)
    st.subheader("Active alerts")
    if alerts:
        st.dataframe(pd.DataFrame(alerts), width="stretch", hide_index=True)
    else:
        st.success("No active alerts.")


def render_prediction(api: BackendAPI) -> None:
    st.subheader("Demand and shortage prediction")
    today = date.today()
    with st.form("prediction_form"):
        group = st.selectbox("Blood group", BLOOD_GROUPS)
        left, right = st.columns(2)
        month = left.number_input("Month", min_value=1, max_value=12, value=today.month)
        day_of_week = right.number_input(
            "Day of week (Monday = 0)", min_value=0, max_value=6, value=today.weekday()
        )
        season = st.selectbox("Season", SEASONS)
        current_stock = st.number_input("Current blood stock", min_value=0, value=80)
        previous_demand = st.number_input("Previous demand", min_value=0, value=78)
        average_usage = st.number_input(
            "Average daily usage", min_value=0.0, value=9.0, step=0.1
        )
        donations = st.number_input("Number of donations", min_value=0, value=20)
        incoming_units = st.number_input("Incoming blood units", min_value=0, value=20)
        hospital_requests = st.number_input("Hospital requests", min_value=0, value=42)
        emergency_cases = st.number_input("Emergency cases", min_value=0, value=4)
        previous_week = st.number_input("Previous week demand", min_value=0, value=61)
        previous_month = st.number_input("Previous month demand", min_value=0, value=244)
        stock_days = (
            float(current_stock) / float(average_usage) if average_usage > 0 else 0.0
        )
        st.caption(f"Calculated stock coverage: {stock_days:.2f} days")
        submitted = st.form_submit_button("Run prediction", type="primary")

    if not submitted:
        return

    payload = {
        "blood_group": group,
        "month": int(month),
        "day_of_week": int(day_of_week),
        "season": season,
        "current_blood_stock": int(current_stock),
        "previous_demand": int(previous_demand),
        "average_daily_usage": float(average_usage),
        "number_of_donations": int(donations),
        "incoming_blood_units": int(incoming_units),
        "hospital_requests": int(hospital_requests),
        "emergency_cases": int(emergency_cases),
        "previous_week_demand": int(previous_week),
        "previous_month_demand": int(previous_month),
        "days_of_stock_remaining": stock_days,
    }
    try:
        result = api.post_json("/predict", payload)
    except BackendAPIError as error:
        show_api_error(error)
        return

    columns = st.columns(2)
    columns[0].metric("Predicted demand", f"{result['predicted_demand']:.2f} units")
    columns[1].metric("Shortage risk", result["shortage_risk"])
    demand_models, shortage_models = st.columns(2)
    with demand_models:
        st.markdown("**Demand model outputs**")
        st.dataframe(
            pd.DataFrame(result["demand_model_predictions"]),
            width="stretch",
            hide_index=True,
        )
    with shortage_models:
        st.markdown("**Shortage model outputs**")
        st.dataframe(
            pd.DataFrame(result["shortage_model_predictions"]),
            width="stretch",
            hide_index=True,
        )


def render_inventory(api: BackendAPI) -> None:
    st.subheader("Inventory")
    try:
        inventory = api.get_json("/inventory").get("items", [])
    except BackendAPIError as error:
        show_api_error(error)
        return

    st.dataframe(pd.DataFrame(inventory), width="stretch", hide_index=True)
    add_csv_download(api, "/export/inventory", "inventory.csv")

    st.markdown("#### Update inventory")
    groups = [item["blood_group"] for item in inventory]
    if not groups:
        st.info("No inventory records are available to update.")
        return
    current = {item["blood_group"]: item for item in inventory}
    with st.form("inventory_update_form"):
        group = st.selectbox("Blood group to update", groups)
        values = current[group]
        stock = st.number_input(
            "Current blood stock",
            min_value=0,
            value=int(values["current_blood_stock"]),
            key=f"inventory_stock_{group}",
        )
        incoming = st.number_input(
            "Incoming blood units",
            min_value=0,
            value=int(values["incoming_blood_units"]),
            key=f"inventory_incoming_{group}",
        )
        usage = st.number_input(
            "Average daily usage",
            min_value=0.0,
            value=float(values["average_daily_usage"]),
            step=0.1,
            key=f"inventory_usage_{group}",
        )
        submitted = st.form_submit_button("Save inventory")
    if submitted:
        try:
            result = api.put_json(
                f"/inventory/{group}",
                {
                    "current_blood_stock": int(stock),
                    "incoming_blood_units": int(incoming),
                    "average_daily_usage": float(usage),
                },
            )
        except BackendAPIError as error:
            show_api_error(error)
        else:
            st.success(f"Inventory for {result['blood_group']} updated.")
            st.rerun()


def render_analytics(api: BackendAPI) -> None:
    st.subheader("Analytics")
    left, right = st.columns(2)
    start_date = left.date_input("Start date", value=None)
    end_date = right.date_input("End date", value=None)
    params = {
        "start_date": start_date.isoformat() if start_date else None,
        "end_date": end_date.isoformat() if end_date else None,
    }
    if start_date and end_date and start_date > end_date:
        st.error("Start date must be on or before end date.")
        return
    try:
        result = api.get_json("/analytics", params=params)
    except BackendAPIError as error:
        show_api_error(error)
        return

    demand = pd.DataFrame(result["demand_trend"])
    stock = pd.DataFrame(result["stock_trend"])
    groups = pd.DataFrame(result["demand_by_group"])
    if not demand.empty:
        st.markdown("#### Historical demand")
        st.line_chart(demand.set_index("label"))
    if not stock.empty:
        st.markdown("#### Stock versus demand")
        st.line_chart(stock.set_index("label"))
    if not groups.empty:
        st.markdown("#### Demand by blood group")
        st.bar_chart(groups.set_index("group"))
    st.markdown("#### Shortage trend")
    st.dataframe(
        pd.DataFrame(result["shortage_trend"]),
        width="stretch",
        hide_index=True,
    )
    add_csv_download(api, "/export/analytics", "analytics.csv")


def render_models(api: BackendAPI) -> None:
    st.subheader("Model performance")
    try:
        result = api.get_json("/models/comparison")
    except BackendAPIError as error:
        show_api_error(error)
        return

    demand_models = result["demand_models"]
    shortage_models = result["shortage_models"]
    best_demand = result.get("demand_best_model") or max(
        demand_models, key=lambda model: model["r2"], default={}
    ).get("model", "Not available")
    best_shortage = result.get("shortage_best_model") or max(
        shortage_models, key=lambda model: model["f1"], default={}
    ).get("model", "Not available")
    left, right = st.columns(2)
    left.metric("Best demand model", best_demand)
    right.metric("Best shortage model", best_shortage)
    left, right = st.columns(2)
    with left:
        st.markdown("#### Demand models")
        st.dataframe(
            pd.DataFrame(demand_models),
            width="stretch",
            hide_index=True,
        )
    with right:
        st.markdown("#### Shortage models")
        st.dataframe(
            pd.DataFrame(shortage_models),
            width="stretch",
            hide_index=True,
        )
    matrix = result.get("shortage_confusion_matrix", {})
    if matrix.get("labels") and matrix.get("values"):
        st.markdown("#### Shortage confusion matrix")
        st.dataframe(
            pd.DataFrame(matrix["values"], index=matrix["labels"], columns=matrix["labels"]),
            width="stretch",
        )
    add_csv_download(api, "/export/models", "model-performance.csv")


def render_alerts(api: BackendAPI) -> None:
    st.subheader("Shortage alerts")
    if st.button("Regenerate alerts"):
        try:
            api.post_json("/alerts/generate")
        except BackendAPIError as error:
            show_api_error(error)
            return
    try:
        alerts = api.get_json("/alerts").get("alerts", [])
    except BackendAPIError as error:
        show_api_error(error)
        return
    if alerts:
        st.dataframe(pd.DataFrame(alerts), width="stretch", hide_index=True)
    else:
        st.success("No active alerts.")


def main() -> None:
    st.title("🩸 Blood Connect AI")
    st.caption("A Streamlit companion for the existing FastAPI prediction and operations API.")
    try:
        api = create_api_client()
    except ValueError as error:
        st.error(f"Invalid BACKEND_API_URL: {error}")
        st.stop()
    with st.sidebar:
        page = st.radio(
            "Workspace",
            ["Overview", "Predictions", "Inventory", "Analytics", "Model performance", "Alerts"],
        )
        st.caption("Connected to the existing FastAPI backend.")

    renderers = {
        "Overview": render_overview,
        "Predictions": render_prediction,
        "Inventory": render_inventory,
        "Analytics": render_analytics,
        "Model performance": render_models,
        "Alerts": render_alerts,
    }
    renderers[page](api)


main()
